from argparse import *
import argparse as arg
import vtracer
import pathlib
from pathlib import Path
from PIL import Image
import imageio.v3 as iio
import rawpy
import io
import os
from pidng.core import RAW2DNG, DNGTags, Tag
import tempfile
class img_params:
    def __init__(
            self, width: int, 
            height: int, 
            quality: int, 
            sampling: str, 
            colormode: str,
            mode_for_svg: str,
            filter_speckle: int,
            color_precision: int,
            layer_diffrence: int,
            corner_threshold, int,
            hierarchical: str,
            compress_raw: bool,
    ):
        self.width = width
        self.height = height
        self.quality = quality
        self.sampling = sampling
        self.colormode = colormode
        self.mode_for_svg =  mode_for_svg
        self.filter_speckle = filter_speckle
        self.color_precision = color_precision
        self.layer_diffrence = layer_diffrence
        self.corner_threshold = corner_threshold
        self.hierarchical = hierarchical
        self.compress_raw = compress_raw
import pathlib
from PIL import Image
RESAMPLING_MAP = {
    "nearest": Image.Resampling.NEAREST,
    "box": Image.Resampling.BOX,
    "bilinear": Image.Resampling.BILINEAR,
    "hamming": Image.Resampling.HAMMING,
    "bicubic": Image.Resampling.BICUBIC,
    "lanczos": Image.Resampling.LANCZOS,
}
def resolve_resampling(value, default=Image.Resampling.LANCZOS) -> Image.Resampling:
    if isinstance(value, Image.Resampling):
        return value
    if isinstance(value, int):
        return Image.Resampling(value)
    if isinstance(value, str):
        return RESAMPLING_MAP.get(value.strip().lower(), default)
    return default
def convert_images(p_input: pathlib.Path, p_output: pathlib.Path, config: img_params):
    ext_input = p_input.suffix.lower()
    ext_output = p_output.suffix.lower()

    pil_formats = {".webp", ".ico", ".bmp", ".tiff", ".gif", ".png", ".jpg", ".jpeg"}
    if ext_input not in pil_formats:
        return

    target = p_output if p_output.suffix else p_output.with_suffix(ext_output)
    out_ext = target.suffix.lower()

    with Image.open(p_input) as img:
        print(f"Making {p_input} to {target}...")

        width = config.width
        height = config.height

        if width is not None and height is not None:
            target_size = (int(width), int(height))
        elif width is not None:
            target_size = (int(width), max(1, round(img.height * (int(width) / img.width))))
        elif height is not None:
            target_size = (max(1, round(img.width * (int(height) / img.height))), int(height))
        else:
            target_size = (img.width, img.height)

        work_img = img
        if target_size != (img.width, img.height):
            resolve_resample = resolve_resampling(config.sampling, default=Image.Resampling.LANCZOS)
            work_img = img.resize(target_size, resolve_resample)

        # Raster -> SVG via vtracer
        if out_ext == ".svg":
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tmp_png:
                trace_src = work_img if work_img.mode in {"RGB", "RGBA"} else work_img.convert("RGBA")
                trace_src.save(tmp_png.name, format="PNG")
                vtracer.convert_image_to_svg_py(
                    tmp_png.name,
                    str(target),
                    colormode=config.mode_for_svg,
                    hierarchical=config.hierarchical,
                    mode=config.mode_for_svga,
                    filter_speckle=config.filter_speckle,
                    color_precision=config.color_precision,
                    layer_difference=config.layer_diffrence,
                    corner_threshold=config.corner_threshold,
                )
            return
        if ext_input == ".raw":
            with rawpy.imread(p_input) as raw:
                rgb = raw.postprocess(use_camera_wb=True, output_bps=8)
            iio.imwrite(p_output, rgb, quality=config.quality)
        if out_ext == ".raw":
            img = iio.imread(p_input)
            tags = DNGTags()
            tags.set(Tag.ImageWidth, img.shape[1])
            tags.set(Tag.ImageLength, img.shape[0])
            tags.set(Tag.BitsPerSample, 8)  # lub 16 dla 16-bitowego TIFF
            tags.set(Tag.SamplesPerPixel, 3)  # RGB
            tags.set(Tag.PhotometricInterpretation, 34892)  # Linear Raw
            r2d = RAW2DNG()
            r2d.options(tags, path=out_ext, compress=config.compress_raw)
            r2d.convert(img, filename=f"{p_output.with_suffix(".dng")}")

        save_kwargs = {}
        if out_ext in {".jpg", ".jpeg"}:
            if work_img.mode not in {"RGB", "L"}:
                work_img = work_img.convert("RGB")
            save_kwargs["format"] = "JPEG"
            if config.quality is not None:
                save_kwargs["quality"] = config.quality
        elif out_ext == ".webp" and config.quality is not None:
            save_kwargs["quality"] = config.quality

        work_img.save(target, **save_kwargs)
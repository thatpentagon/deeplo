from argparse import *
import argparse as arg
import vtracer
import pathlib
from pathlib import Path
from PIL import Image
import io
import os
import tempfile
class img_params:
    def __init__(self, width: int, height: int, quality: int):
        self.width = width
        self.height = height
        self.quality = quality
import pathlib
from PIL import Image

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
            work_img = img.resize(target_size, Image.Resampling.LANCZOS)

        # Raster -> SVG via vtracer
        if out_ext == ".svg":
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tmp_png:
                trace_src = work_img if work_img.mode in {"RGB", "RGBA"} else work_img.convert("RGBA")
                trace_src.save(tmp_png.name, format="PNG")
                vtracer.convert_image_to_svg_py(
                    tmp_png.name,
                    str(target),
                    colormode="color",
                    hierarchical="stacked",
                    mode="spline",
                    filter_speckle=4,
                    color_precision=6,
                    layer_difference=16,
                    corner_threshold=60,
                )
            return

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
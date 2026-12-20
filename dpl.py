from argparse import *
import argparse as arg
import vtracer
from pathlib import *
from converter_support import *
parser = arg.ArgumentParser(description="Image Converting Suite")

parser.add_argument("-i", "--input", help="What file to convert?", type=str)

parser.add_argument("-o", "--output", type=str, default="test.png", help="expected result")
parser.add_argument("--quality", type=int, default=100, help="Quality of result (especialy jpeg, jpg)")
parser.add_argument("--width", type=int, help="Width of result")
parser.add_argument("--height", type=int, help="Height of result")
parser.add_argument("--sampling", type=str, help="Sampling for resizing", default="LANCZOS")
parser.add_argument("--mode", type=str, help="Mode for svg conversion")
parser.add_argument("--filter_speckle", type=int, help="filter speckle for svg")
parser.add_argument("--color_precision", type=int, help="color precision for svg")
parser.add_argument("--layer_diffrence", type=int, help="Layer diffrence for svg")
parser.add_argument("--corner_threshold", type=int, help="corner threshold for svg")
parser.add_argument("--hierarchical", type=str, help="hierarchical for svg's")
parser.add_argument("--compress_raw", type=bool, help="compressing .raw file (NEW)")

args = parser.parse_args()
conf = img_params(
    width=args.width,
    height=args.height,
    quality=args.quality,
    sampling=args.sampling,
    colormode=args.colormode,
    mode_for_svg=args.mode,
    filter_speckle=args.filter_speckle, 
    color_precision=args.color_precision,
    layer_diffrence=args.layer_diffrence,
    corner_threshold=args.corner_threshold,
    hierarchical=args.hierarchical,
    compress_raw=args.compress_raw
)

if args.input == None:
    print("You need a file to proceed")
else:
    p_input = pathlib.Path(args.input)
    p_output = pathlib.Path(args.output)

    convert_images(p_input,p_output,conf)
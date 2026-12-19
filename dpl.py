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
args = parser.parse_args()
conf = img_params(
    width=args.width,
    height=args.height,
    quality=args.quality
)

if args.input == None:
    print("You need a file to proceed")
else:
    p_input = pathlib.Path(args.input)
    p_output = pathlib.Path(args.output)

    convert_images(p_input,p_output,conf)
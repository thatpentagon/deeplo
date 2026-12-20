#!/bin/sh
mkdir build
mkdir build_nuitka
.venv/bin/python -m nuitka \
                --standalone \
                --follow-imports \
                --include-package=PIL \
                --include-package=markdown_it \
                --include-package=pygments \
                --include-package-data=pygments \
                --include-package=vtracer \
                --include-package-data=vtracer \
                --output-dir=build_nuitka \
                --jobs=4 \
                dpl.py
#!/usr/bin/env python3
#
# gcode-with-thumbnail-thumbnailer.py - A Gnome 3 thumbnailer for gcode with an embedded thumbnail
#
#    Copyright (C) 2022 Peter Ellens <ellensp@hotmail.com>
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/gpl>.

#    # Contains code from the jpg re-encoder thumbnail post processor script:
#    https://raw.githubusercontent.com/alexqzd/Marlin/Gcode-preview/Slicer%20post-processing%20scripts/PrusaSlicer_JPEG_Preview.py
#    and  https://github.com/MestreLion/icns-thumbnailer

# added some fixes for JPEG/PNG and GLib
# Rewritten to use gcode-thumbnail-tool (gcode) and pybgcode (bgcode).

import io
import sys

import gcode_thumbnail_tool
from PIL import Image

BGCODE_MAGIC = b"GCDE"


def is_bgcode(path: str) -> bool:
    with open(path, "rb") as f:
        return f.read(len(BGCODE_MAGIC)) == BGCODE_MAGIC


def bgcode_images(path: str) -> list[Image.Image]:
    import pybgcode  # lazy: the bgcode-bin route only needs gcode-thumbnail-tool

    f = pybgcode.open(path, "rb")
    try:
        thumbs = pybgcode.read_thumbnails(f)
    finally:
        pybgcode.close(f)
    return [Image.open(io.BytesIO(t["bytes"])) for t in thumbs]


def gcode_images(path: str) -> list[Image.Image]:
    result = gcode_thumbnail_tool.extract_thumbnails_from_gcode_file(path)
    return result.images if result else []


def fit(image: Image.Image, size: int) -> Image.Image:
    width, height = image.size
    if size <= 0 or max(width, height) <= size:
        return image
    scale = size / max(width, height)
    new_size = (max(1, int(width * scale)), max(1, int(height * scale)))
    return image.resize(new_size, Image.LANCZOS)


def make_thumbnail(inputname: str, outputname: str, size: int = 0) -> int:
    if is_bgcode(inputname):
        images = bgcode_images(inputname)
    else:
        images = gcode_images(inputname)
    if not images:
        sys.stderr.write("gcode: Thumbnail data not found in %s\n" % inputname)
        return 1

    largest = max(images, key=lambda image: image.size[0] * image.size[1])
    fit(largest, size).convert("RGBA").save(outputname, format="PNG")
    sys.stderr.write("gcode: Thumbnail saved: %s\n" % outputname)
    return 0


def main(argv) -> int:
    try:
        args = argv[1], argv[2], int((argv[3:4] or [0])[0])
        if len(argv) > 4:
            raise IndexError
    except (ValueError, IndexError):
        sys.stderr.write("gcode: Usage: %s inputfile outputfile [size]\n" % argv[0])
        return 1

    sys.stderr.write("gcode: Processing %s\n" % ", ".join(f'"{w}"' for w in argv))
    return make_thumbnail(*args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))

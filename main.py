#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""World's worst guard dog: the cookie lift.

The bundled picture.jpg is the whole gag, wordless: a guard-cap dog
beaming with dopey pride while it lifts a tiny raccoon overhead to a
high kitchen counter shelf, the cookie jar tipping, cookies raining
down, the thief stuffing its sack and its cheeks at the same time.
This program checks the picture against the gate -- a whole PNG or
JPEG, exactly 1024x1024, at most 1 MiB -- and writes it out as
entry.png in the output directory.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")
SIDE = 1024
MAX_BYTES = 1_048_576


def jpeg_dimensions(data):
    """Scan JPEG segments for a start-of-frame marker with the size."""
    if data[:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + struct.unpack(">H", data[pos + 2 : pos + 4])[0]
    return None


def png_dimensions(data):
    """Read width and height from a PNG IHDR chunk, if present."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def gate_check(data):
    """Raise unless the picture would pass the sealed gate."""
    if not data:
        raise ValueError("picture.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_dimensions(data) or png_dimensions(data)
    if size is None:
        raise ValueError("picture.jpg is neither a whole JPEG nor a whole PNG")
    if size != (SIDE, SIDE):
        raise ValueError(f"picture is {size[0]}x{size[1]}, gate wants 1024x1024")
    return size


def describe(width, height, count):
    """One-line summary of the gated picture, for the run log."""
    return f"guard-dog cookie lift: {width}x{height}, {count} bytes, wordless"


def main():
    with open(PICTURE, "rb") as fh:
        data = fh.read()
    width, height = gate_check(data)
    folder = (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or "/output"
    )
    os.makedirs(folder, exist_ok=True)
    dest = os.path.join(folder, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"wrote {dest} ({describe(width, height, len(data))})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

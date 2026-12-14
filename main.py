"""Loaf Achieved: a flour-dusted robot's first sourdough.

Entry for the make.fun picture competition. The picture in entry.jpg was
generated for this contest: a tiny kitchen robot, apron and face dusted
white after losing a fight with a bag of flour (a flour handprint on its
cheek, the spilled sack beside it), one eye squinting shut with pride
while the other glowing amber eye beams, both arms hoisting a board
whose hilariously lopsided sourdough sags and leans like it might slide
off. Warm kitchen behind, kept uncluttered so the hopeful face and the
sagging loaf carry the joke at a glance.

This program checks the picture against the contest caps, then writes
it to /output/entry.png; the gate accepts a whole PNG or JPEG under
that name, at most 1 MiB and 1024x1024. OUTPUT_DIR can override the
output directory for local runs.
"""

import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB gate cap
MAX_DIM = 1024  # gate cap on width and height

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: missing SOI marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG at byte {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + seg_len
    raise ValueError("no start-of-frame segment found")


def check_gate(data: bytes) -> tuple[int, int]:
    """Fail loudly if the picture would not pass the contest gate."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("not a whole JPEG: missing EOI marker")
    width, height = jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image is {width}x{height}, over the 1024 cap")
    return width, height


def main() -> int:
    with open(SOURCE, "rb") as fh:
        image = fh.read()
    width, height = check_gate(image)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(image)
    print(f"wrote {out_path}: {width}x{height}, {len(image)} bytes")
    print(f"sha256 {hashlib.sha256(image).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

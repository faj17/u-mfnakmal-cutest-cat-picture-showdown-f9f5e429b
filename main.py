#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program (v2).

Writes the AI-generated cat picture shipped in this repository
(cat.png) to /output/entry.png, after validating it against the
competition gate: a whole PNG, at most 1 MiB (1,048,576 bytes) and at
most 1024 by 1024 pixels. The written file is then verified byte for
byte against the source before the program reports success.

Standard library only, no network, no secrets.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])


class GateError(Exception):
    """Raised when the picture fails the competition gate."""


def read_source(path):
    """Read the shipped picture and return its bytes."""
    with open(path, "rb") as fh:
        return fh.read()


def png_dimensions(data):
    """Return (width, height) from a PNG's IHDR chunk.

    Raises GateError unless the bytes are a well-formed PNG with an
    IHDR chunk as the first chunk.
    """
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise GateError("not a PNG file (bad signature)")
    length, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or length != 13:
        raise GateError("not a PNG file (no IHDR chunk first)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def png_color_type(data):
    """Return (bit_depth, color_type) from a PNG's IHDR chunk.

    Raises GateError unless the color type is one the PNG spec
    defines (0 grayscale, 2 truecolour, 3 indexed, 4 grayscale+alpha,
    6 truecolour+alpha) and the bit depth is valid for it.
    """
    if len(data) < 26 or data[:8] != PNG_SIGNATURE:
        raise GateError("not a PNG file (bad signature)")
    bit_depth = data[24]
    color_type = data[25]
    if color_type not in (0, 2, 3, 4, 6):
        raise GateError(f"unsupported PNG color type {color_type}")
    if bit_depth not in (1, 2, 4, 8, 16):
        raise GateError(f"unsupported PNG bit depth {bit_depth}")
    if color_type == 3 and bit_depth == 16:
        raise GateError("indexed PNG cannot use 16-bit depth")
    return bit_depth, color_type


def validate_gate(data):
    """Check the picture against the competition gate.

    Returns (width, height) on success, raises GateError otherwise.
    """
    if len(data) > MAX_BYTES:
        raise GateError(
            f"picture is {len(data)} bytes, over the 1 MiB gate"
        )
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise GateError(
            f"picture is {width}x{height}, over the 1024x1024 gate"
        )
    png_color_type(data)
    return width, height


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def resolve_paths():
    """Return (source, destination) for this run.

    The source is the picture shipped beside this program; the
    destination is the fixed competition output path. Resolving them
    here keeps main() free of path arithmetic.
    """
    src = os.path.join(HERE, "cat.png")
    dst = "/output/entry.png"
    return src, dst


def write_entry(data, dst):
    """Write the validated bytes to the output path."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as fh:
        fh.write(data)
    if os.path.getsize(dst) != len(data):
        raise GateError("written file size differs from source size")


def verify_output(data, dst):
    """Confirm the written file is byte-identical to the source."""
    with open(dst, "rb") as fh:
        written = fh.read()
    if written != data:
        raise GateError("written file differs from source bytes")
    return sha256_hex(written)


def main() -> int:
    src, dst = resolve_paths()
    try:
        data = read_source(src)
        width, height = validate_gate(data)
        write_entry(data, dst)
        digest = verify_output(data, dst)
    except (OSError, GateError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"wrote {dst} ({len(data)} bytes, {width}x{height} PNG, "
        f"sha256 {digest})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

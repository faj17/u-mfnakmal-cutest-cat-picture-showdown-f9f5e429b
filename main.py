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
SRC = os.path.join(HERE, "cat.png")
DST = "/output/entry.png"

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
    return width, height


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def write_entry(data, dst):
    """Write the validated bytes to the output path."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as fh:
        fh.write(data)


def verify_output(data, dst):
    """Confirm the written file is byte-identical to the source."""
    with open(dst, "rb") as fh:
        written = fh.read()
    if written != data:
        raise GateError("written file differs from source bytes")
    return sha256_hex(written)


def main() -> int:
    try:
        data = read_source(SRC)
        width, height = validate_gate(data)
        write_entry(data, DST)
        digest = verify_output(data, DST)
    except (OSError, GateError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"wrote {DST} ({len(data)} bytes, {width}x{height} PNG, "
        f"sha256 {digest})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

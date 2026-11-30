#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program.

Writes the AI-generated cat picture shipped in this repository
(cat.png) to /output/entry.png. Deterministic, standard library only,
no network, no secrets.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "cat.png")
DST = "/output/entry.png"


def main() -> int:
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    size = os.path.getsize(DST)
    digest = hashlib.sha256(open(DST, "rb").read()).hexdigest()
    print(f"wrote {DST} ({size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

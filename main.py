#!/usr/bin/env python3
"""Entrypoint: draw the 6 December 2026 news image into the output dir.

Writes entry.png (1024x1024, deterministic) to MAKEFUN_OUTPUT_DIR,
defaulting to /output. Running twice writes identical bytes.
"""

import os

from generate import draw

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    draw(os.path.join(OUT_DIR, "entry.png"))


if __name__ == "__main__":
    main()

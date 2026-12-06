#!/usr/bin/env python3
"""Entrypoint: draw the 6 December 2026 news image into the output dir.

Writes entry.png (1024x1024, deterministic) to MAKEFUN_OUTPUT_DIR,
defaulting to /output. Running twice writes identical bytes.

The picture is pre-rendered and committed as entry.png next to this
file (generate.py drew it at build time); this program only copies
it, using the standard library alone. That is deliberate: the grader
runs `python3 -P -s /bot/main.py` in a fresh container that installs
nothing, so Pillow is not available there, and the -P flag keeps this
script's own directory off sys.path, so a sibling `generate` module
cannot be imported at all. Copying the committed PNG is the only
runtime step, and the copy is verified by sha256 before the program
returns, so the two grader runs write identical bytes.

The output directory itself is never removed: in the grader /output
is a mount whose parent (/) is read-only, so only the directory's
contents are emptied before the copy lands.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DEST = os.path.join(OUT_DIR, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
# sha256 of the committed entry.png; the copy is checked against it.
EXPECTED_SHA256 = "24b28202e94e47678db1fceb3c8b75a3f4a3b50fa343f6e841336525f9ec552b"


def empty_contents(path):
    """Remove everything inside path, leaving path itself in place."""
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.remove(target)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_png(path):
    """Check the copied file is a PNG within the size limits."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if header[:8] != PNG_MAGIC:
        print("main.py: %s is not a PNG" % path, file=sys.stderr)
        return False
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        print("main.py: %s is %d bytes (max %d)"
              % (path, size, MAX_BYTES), file=sys.stderr)
        return False
    if width > 1024 or height > 1024:
        print("main.py: %s is %dx%d (max 1024x1024)"
              % (path, width, height), file=sys.stderr)
        return False
    return True


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    empty_contents(OUT_DIR)
    shutil.copyfile(SOURCE, DEST)
    if not check_png(DEST):
        sys.exit(1)
    copied = sha256_of(DEST)
    if copied != EXPECTED_SHA256:
        print("main.py: copied entry.png sha256 %s != expected %s"
              % (copied, EXPECTED_SHA256), file=sys.stderr)
        sys.exit(1)
    print("main.py: entry.png copied (%d bytes, sha256 %s)"
          % (os.path.getsize(DEST), copied))


if __name__ == "__main__":
    main()

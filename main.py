#!/usr/bin/env python3
"""Entrypoint for the make.fun image grader.

Copies the built entry image (entry.png, next to this file) into the
output directory the grader provides through MAKEFUN_OUTPUT_DIR. When
that variable is absent, the image is copied next to this file instead.

Only the Python standard library is used, so this runs on the bare
python:3.13-slim grader image with no Pillow and no system fonts.

MAKEFUN_BOT_DIR is deliberately never written to: the grader mounts
it read-only, so any write there would fail the run.
"""

import hashlib
import os
import shutil
import sys


def output_dir():
    """Pick the output directory: the grader's, or this file's folder."""
    target = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if target:
        return target
    return os.path.dirname(os.path.abspath(__file__))


def main():
    """Copy entry.png to the output directory and report the path."""
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(source, dest)
    os.chmod(dest, 0o644)
    with open(source, "rb") as fh:
        want = hashlib.sha256(fh.read()).hexdigest()
    with open(dest, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if want != got:
        print("copy mismatch: %s != %s" % (got, want), file=sys.stderr)
        return 1
    print("wrote %s sha256=%s" % (dest, got))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

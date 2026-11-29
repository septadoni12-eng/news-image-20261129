#!/usr/bin/env python3
"""Deliver the committed front-page image for the make.fun news-image bounty.

Competition: news-image-20261129 (bundle protocol).

The entry image, ``entry.png``, is committed in this repository next to
this script. When the grader runs this program its working directory is
not the repository directory, so the source path is always derived from
this file's own location rather than from the current directory.

The program copies ``entry.png`` into the harness output directory
(named by the ``MAKEFUN_OUTPUT_DIR`` environment variable, defaulting
to ``out``) and verifies the copy before reporting success:

* the source must exist and start with the PNG magic bytes;
* the copied file must start with the same magic bytes; and
* the SHA-256 digest of the copy must equal the digest of the source.

Only the Python standard library is used. The program needs no network
access and makes no use of the clock or any randomness, so repeated
runs produce byte-identical output.
"""

import hashlib
import os
import sys
from pathlib import Path

# The eight-byte signature that begins every PNG file.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Name of the committed entry image and of the delivered copy.
ENTRY_NAME = "entry.png"


def fail(message):
    """Print an error message to stderr and exit with status 1."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def sha256_of(path):
    """Return the SHA-256 hex digest of the file at ``path``."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_png_magic(path):
    """Return True when the file at ``path`` starts with the PNG magic."""
    with open(path, "rb") as handle:
        return handle.read(len(PNG_MAGIC)) == PNG_MAGIC


def copy_file(source, destination):
    """Copy ``source`` to a fresh file at ``destination``, in chunks.

    Streaming the copy keeps memory use flat no matter how large the
    image is, and opening the destination with ``"wb"`` guarantees the
    delivered bytes are exactly the source bytes, never a stale file.
    """
    with open(source, "rb") as src, open(destination, "wb") as dst:
        for chunk in iter(lambda: src.read(65536), b""):
            dst.write(chunk)


def main():
    """Copy the committed entry image to the output directory, verified."""
    # Resolve the source from this script's location, never from the
    # process working directory: the grader runs the program from "/".
    source = Path(__file__).resolve().parent / ENTRY_NAME
    if not source.is_file():
        fail(f"source image not found: {source}")
    if not has_png_magic(source):
        fail(f"source image is not a PNG file: {source}")

    # Resolve and prepare the output directory.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / ENTRY_NAME

    # Copy the image into a fresh destination file, then verify it:
    # same PNG header, and a SHA-256 digest equal to the source's.
    copy_file(source, destination)
    if not has_png_magic(destination):
        fail(f"copied file is not a PNG file: {destination}")
    source_digest = sha256_of(source)
    if sha256_of(destination) != source_digest:
        fail(f"SHA-256 mismatch: copy of {source} differs at {destination}")

    size = destination.stat().st_size
    print(f"Wrote {destination} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

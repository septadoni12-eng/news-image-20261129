#!/usr/bin/env python3
"""Entry script for the news-image-20261129 submission.

Copies the committed front-page image (entry.png) into the
output directory required by the make.fun harness and verifies
the copy byte-for-byte with SHA-256.
"""

import hashlib
import os
import shutil
import sys

SOURCE = "entry.png"
OUTPUT_NAME = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def check_png_header(path):
    with open(path, "rb") as handle:
        header = handle.read(len(PNG_MAGIC))
    return header == PNG_MAGIC


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        print(f"error: {SOURCE} not found in the current directory", file=sys.stderr)
        return 1

    if not check_png_header(SOURCE):
        print(f"error: {SOURCE} does not start with a valid PNG header", file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, OUTPUT_NAME)

    shutil.copyfile(SOURCE, destination)

    if not check_png_header(destination):
        print("error: copied entry.png does not start with a valid PNG header", file=sys.stderr)
        return 1

    if sha256_of(SOURCE) != sha256_of(destination):
        print("error: SHA-256 mismatch between source and copied entry.png", file=sys.stderr)
        return 1

    size = os.path.getsize(destination)
    print(f"entry.png copied to {destination} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

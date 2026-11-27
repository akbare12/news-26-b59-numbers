#!/usr/bin/env python3
"""Entry point for news-image-20261126 (account b59, V57 numbers layout).

The image is rendered at build time by gen.py (Pillow) and committed to
this repository as entry.png. This program is deliberately tiny and uses
only the Python standard library, because the grader runs it with no
third-party packages installed: it copies entry.png from the repository
into MAKEFUN_OUTPUT_DIR as entry.png, byte for byte, and verifies the
copy (PNG signature, size cap of 1 MiB, 1024x1024 or smaller, matching
sha256) before reporting success. It never touches the network, never
runs gen.py, and never reads anything outside the repository.
"""
import hashlib
import os
import shutil
import sys

ENTRY_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def repo_root():
    """Directory holding this file; the repository root at the commit."""
    return os.path.dirname(os.path.abspath(__file__))


def output_dir():
    """Writable output directory from the environment, defaulting to out."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def destination():
    """Full path of the entry file this program must write."""
    return os.path.join(output_dir(), ENTRY_NAME)


def source_path():
    """Full path of the committed image this program must copy."""
    return os.path.join(repo_root(), ENTRY_NAME)


def sha256_file(path):
    """SHA-256 hex digest of a file, streamed in 64 KiB blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def png_dimensions(path):
    """Width and height from a PNG IHDR chunk, without any imaging library."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    return width, height


def check_source(path):
    """Validate the committed image before copying it anywhere."""
    if not os.path.isfile(path):
        raise FileNotFoundError("missing committed image: %s" % path)
    size = os.path.getsize(path)
    if size <= 0:
        raise ValueError("committed image is empty: %s" % path)
    if size > MAX_BYTES:
        raise ValueError("committed image exceeds 1 MiB: %d bytes" % size)
    width, height = png_dimensions(path)
    if width <= 0 or height <= 0:
        raise ValueError("committed image has no size: %dx%d" % (width, height))
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError("committed image exceeds 1024x1024: %dx%d" % (width, height))
    return size, width, height


def copy_entry():
    """Copy entry.png to the output directory and verify the copy."""
    src = source_path()
    size, width, height = check_source(src)
    dst = destination()
    if os.path.abspath(src) == os.path.abspath(dst):
        return dst, size, width, height, sha256_file(dst)
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    shutil.copyfile(src, dst)
    copied_size = os.path.getsize(dst)
    if copied_size != size:
        raise ValueError("copy size mismatch: %d != %d" % (copied_size, size))
    if sha256_file(dst) != sha256_file(src):
        raise ValueError("copy sha256 mismatch for %s" % dst)
    return dst, size, width, height, sha256_file(dst)


def report(dst, size, width, height, digest):
    """One-line human-readable confirmation of the written entry."""
    sys.stdout.write(
        "entry written: %s (%dx%d, %d bytes, sha256 %s, byte-for-byte copy)\n"
        % (dst, width, height, size, digest)
    )
    sys.stdout.flush()


def main():
    dst, size, width, height, digest = copy_entry()
    report(dst, size, width, height, digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

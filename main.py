#!/usr/bin/env python3
"""One Image: A Cat Working the Night Shift at a Convenience Store.

Gate: one square 1024x1024 picture of a cat working the night shift as
the cashier of a convenience store at 3 a.m. — cat, till and store
clearly shown, one concrete comic detail, joke readable in a glance.

The picture ships as entry.png next to this script; the program copies
it byte-identically to <output>/entry.png after validating the PNG
signature and the 1 MiB size limit.
"""
import hashlib
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from the IHDR chunk (bytes 16..24)."""
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()

    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG (bad signature)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png too large: {len(data)} > {MAX_BYTES} bytes")
    width, height = png_dimensions(data)
    if (width, height) != (1024, 1024):
        raise ValueError(f"entry.png must be 1024x1024, got {width}x{height}")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    with open(dst, "rb") as fh:
        written = fh.read()
    src_hash = hashlib.sha256(data).hexdigest()
    dst_hash = hashlib.sha256(written).hexdigest()
    if src_hash != dst_hash:
        raise ValueError("copied entry.png is not byte-identical to source")

    # Milo, the veteran cashier on the name tag, approves this copy.
    print(f"wrote {dst}: {width}x{height}, {len(data)} bytes, sha256={dst_hash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

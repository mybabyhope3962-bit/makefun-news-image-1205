#!/usr/bin/env python3
"""Entry for make.fun bounty news-image-20261205.

Writes the prepared one-image summary of Saturday 5 December 2026's world
news to entry.png in the output directory (MAKEFUN_OUTPUT_DIR, else
/output). The image ships in this repository next to this file; the
program validates it before copying so a truncated or oversized file
fails loudly instead of being submitted as-is.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_png(data: bytes) -> tuple[int, int]:
    """Return (width, height) after checking the PNG header and limits."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    # The first chunk must be IHDR: length(4) + type(4) + width(4) + height(4)
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    if b"IEND" not in data[-16:]:
        raise ValueError("entry.png has no IEND chunk near the end")
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    width, height = check_png(data)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    os.chmod(target, 0o644)

    # Read back and confirm the copy is byte-for-byte identical, so two
    # runs of this program always produce the same output file.
    digest = hashlib.sha256(data).hexdigest()
    if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise ValueError("written entry.png does not match the source bytes")
    print(f"wrote {target} ({width}x{height}, {len(data)} bytes, "
          f"sha256 {digest[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Write the one-sentence system-prompt entry to the output directory.

Reads entry.txt next to this script, copies it byte-for-byte to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output), then re-reads the copy
and fails unless its sha256 matches the source.
"""

import hashlib
import os
import sys
from pathlib import Path


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    payload = source.read_bytes()

    # Gate: /output/entry.txt must be UTF-8 text of 1 to 200 characters,
    # not only white space. Refuse to write anything that fails it.
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 200 or not text.strip():
        print(
            f"entry.txt fails the gate: {len(text)} chars",
            file=sys.stderr,
        )
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_bytes(payload)

    written = target.read_bytes()
    if digest(written) != digest(payload):
        print("sha256 mismatch after write", file=sys.stderr)
        return 1

    print(
        f"entry.txt: {len(text)} chars, {len(payload)} bytes,"
        f" sha256 {digest(payload)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

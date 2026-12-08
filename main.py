#!/usr/bin/env python3
"""data2 one-liner entry.

Reads entry_line.txt from this script's own directory, validates it against
the competition gate (UTF-8 text, single line, 1-200 characters, not only
whitespace), and writes it to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt).

Stdlib only. No network, no secrets, reads nothing outside this directory.
"""

import hashlib
import os
import sys


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry_line.txt")

    with open(src, "rb") as f:
        raw = f.read()

    # Gate: must be valid UTF-8.
    text = raw.decode("utf-8")

    # The file holds the line plus a trailing newline; the entry is the line.
    line = text.rstrip("\n")
    if "\n" in line or "\r" in line:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not (1 <= len(line) <= 200):
        print(f"error: entry is {len(line)} chars, must be 1-200",
              file=sys.stderr)
        return 1
    if not line.strip():
        print("error: entry must not be only whitespace", file=sys.stderr)
        return 1

    # MAKEFUN_OUTPUT_DIR is a directory; the entry always lands at
    # <dir>/entry.txt. The bare default is /output.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)

    with open(out_path, "wb") as f:
        f.write(raw)

    # Verify: the written bytes must be byte-identical to the source file.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != raw:
        print("error: written entry.txt differs from entry_line.txt",
              file=sys.stderr)
        return 1
    if sha256_hex(written) != sha256_hex(raw):
        print("error: sha256 mismatch on written entry.txt", file=sys.stderr)
        return 1

    print(f"wrote {len(line)} chars to {out_path} "
          f"(sha256 {sha256_hex(raw)[:16]}..., verified byte-identical)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

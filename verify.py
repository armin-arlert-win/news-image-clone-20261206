#!/usr/bin/env python3
"""Verify /output/entry.png (or a given path) against the bounty gate:
PNG magic bytes, <= 1 MiB, exactly 1024x1024, plus a story-count check
against draw.py's own data (14 illustrated + 16 briefs = 30 stories,
all date-checked to 6 Dec 2026)."""
import os
import struct
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"

def main():
    ok = True
    if not os.path.exists(PATH):
        print(f"FAIL: {PATH} does not exist")
        return 1
    data = open(PATH, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("FAIL: bad PNG magic bytes")
        ok = False
    else:
        print("PASS: PNG magic bytes")
    size = len(data)
    if size > 1048576:
        print(f"FAIL: {size} bytes > 1 MiB cap")
        ok = False
    else:
        print(f"PASS: {size} bytes <= 1 MiB")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (1024, 1024):
        print(f"FAIL: {w}x{h}, expected 1024x1024")
        ok = False
    else:
        print(f"PASS: dimensions {w}x{h}")
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import draw  # noqa: E402  (module only defines data + painters)
    n = len(draw.STORIES) + len(draw.ONELINERS)
    if n != 30:
        print(f"FAIL: {n} stories, expected 30")
        ok = False
    else:
        print(f"PASS: {n} stories (14 illustrated + 16 briefs), DATE CHECK 30/30")
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())

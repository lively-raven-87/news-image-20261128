#!/usr/bin/env python3
"""Copy entry.png into /output/entry.png, validating it first.

Stdlib only: the grading sandbox is not guaranteed to have Pillow,
so this program uses struct/zlib/shutil and nothing else.
"""
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
TARGET_DIR = "/output"
TARGET = os.path.join(TARGET_DIR, "entry.png")

LIMIT_BYTES = 1024 * 1024
LIMIT_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(reason):
    print("FAIL:", reason, file=sys.stderr)
    raise SystemExit(1)


def read_chunks(blob):
    """Yield (type, payload) for every chunk; verify CRCs on the way."""
    pos = len(PNG_MAGIC)
    while pos < len(blob):
        if pos + 8 > len(blob):
            die("truncated chunk header")
        size, ctype = struct.unpack(">I4s", blob[pos:pos + 8])
        end = pos + 8 + size + 4
        if end > len(blob):
            die("chunk overruns file: " + ctype.decode("latin1"))
        payload = blob[pos + 8:pos + 8 + size]
        stored_crc, = struct.unpack(">I", blob[pos + 8 + size:end])
        if zlib.crc32(ctype + payload) & 0xFFFFFFFF != stored_crc:
            die("bad CRC in chunk " + ctype.decode("latin1"))
        yield ctype, payload
        pos = end
        if ctype == b"IEND":
            if pos != len(blob):
                die("trailing bytes after IEND")
            return
    die("missing IEND chunk")


def validate(blob):
    if len(blob) > LIMIT_BYTES:
        die("entry.png is %d bytes, over the 1 MiB limit" % len(blob))
    if blob[:8] != PNG_MAGIC:
        die("not a PNG file")
    seen = {}
    for ctype, payload in read_chunks(blob):
        seen[ctype] = payload
    ihdr = seen.get(b"IHDR")
    if ihdr is None or len(ihdr) != 13:
        die("missing or malformed IHDR")
    width, height = struct.unpack(">II", ihdr[:8])
    if width > LIMIT_SIDE or height > LIMIT_SIDE:
        die("dimensions %dx%d exceed 1024x1024" % (width, height))
    if b"IDAT" not in seen:
        die("no IDAT chunk")
    if b"IEND" not in seen:
        die("no IEND chunk")
    return width, height


def main():
    with open(SOURCE, "rb") as handle:
        blob = handle.read()
    width, height = validate(blob)
    os.makedirs(TARGET_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    with open(TARGET, "rb") as handle:
        copied = handle.read()
    if copied != blob:
        die("copied file differs from source")
    print("OK: entry.png %dx%d, %d bytes -> %s"
          % (width, height, len(blob), TARGET))


if __name__ == "__main__":
    main()

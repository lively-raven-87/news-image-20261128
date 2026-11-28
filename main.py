#!/usr/bin/env python3
"""Hand in the 28 November 2026 front page.

Copies entry.png (the drawn front page shipped in this repository) to the
output directory after checking it is a whole, in-limits PNG. Standard
library only: struct and zlib read the PNG chunks and verify every CRC, so
the program runs in a bare grader sandbox with no Pillow installed.
"""

import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def fail(message):
    print("main.py: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_chunks(data):
    """Yield (type, payload) for each PNG chunk, verifying CRCs."""
    if data[:8] != PNG_MAGIC:
        fail("entry.png is not a PNG (bad signature)")
    pos = 8
    while pos < len(data):
        if pos + 8 > len(data):
            fail("entry.png is truncated inside a chunk header")
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        end = pos + 8 + length + 4
        if end > len(data):
            fail("entry.png is truncated inside chunk %r" % kind)
        payload = data[pos + 8:pos + 8 + length]
        stored_crc, = struct.unpack(">I", data[pos + 8 + length:end])
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != stored_crc:
            fail("entry.png has a bad CRC in chunk %r" % kind)
        yield kind, payload
        pos = end
        if kind == b"IEND":
            break
    if pos != len(data):
        fail("entry.png has trailing bytes after IEND")


def dimensions(data):
    """Return (width, height, bit depth, colour type) from the IHDR chunk."""
    for kind, payload in read_chunks(data):
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack(">IIBB",
                                                         payload[:10])
            return width, height, depth, colour
    fail("entry.png has no IHDR chunk")


CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


def check_image_data(data, width, height, depth, colour):
    """Decompress the IDAT stream and check it holds a full image."""
    if depth != 8 or colour not in CHANNELS:
        fail("entry.png uses bit depth %d / colour type %d, unsupported"
             % (depth, colour))
    packed = b"".join(payload for kind, payload in read_chunks(data)
                      if kind == b"IDAT")
    if not packed:
        fail("entry.png has no IDAT chunk")
    try:
        raw = zlib.decompress(packed)
    except zlib.error as exc:
        fail("entry.png IDAT does not decompress: %s" % exc)
    expected = height * (1 + width * CHANNELS[colour])
    if len(raw) != expected:
        fail("entry.png decompresses to %d bytes, expected %d"
             % (len(raw), expected))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        fail("entry.png is missing from the repository")
    with open(source, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB cap" % len(data))
    width, height, depth, colour = dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        fail("entry.png is %dx%d, over the 1024x1024 cap" % (width, height))
    check_image_data(data, width, height, depth, colour)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(data)
    print("main.py: wrote %s (%d bytes, %dx%d)" % (target, len(data),
                                                   width, height))


if __name__ == "__main__":
    main()

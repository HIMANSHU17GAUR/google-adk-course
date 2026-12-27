"""Draws a small picture of a broken parcel, so that we need no photo of a real customer."""

import struct
import zlib
from pathlib import Path


def pixel(x: int, y: int) -> bytes:
    if 60 < x < 260 and 60 < y < 200:                       # the parcel
        if abs((x - 60) - (y - 60) * 1.4) < 9:              # a long hole across it
            return bytes((20, 20, 20))
        if 150 < x < 170:                                   # the tape
            return bytes((230, 210, 170))
        return bytes((176, 124, 72))
    return bytes((225, 230, 235))


def draw(file: Path, width: int = 320, height: int = 240) -> None:
    rows = b"".join(b"\0" + b"".join(pixel(x, y) for x in range(width)) for y in range(height))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    file.parent.mkdir(exist_ok=True)
    file.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head)
                     + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    draw(Path("data/parcel.png"))
    print("data/parcel.png is ready")

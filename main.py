"""Saturday 5 December 2026 in one picture: the runnable half of the entry.

entry.png beside this file was drawn by render_page.py from reporting first
published on 5 December 2026 - a lead story (Kyiv bombed on a third night) and
ten cards for Riyadh, Hormuz, Sarov, the Wall Street close, US payrolls, the
OECD forecast, El Nino, Sydney's heat, the East African landslides and the
roadside bomb in India. Every picture is geometry drawn by this repository;
each card names its region, its field and when in the day the news broke.

This file is what the sandbox runs. It proves the PNG is whole and inside the
gate's limits, then writes exactly those bytes to the output directory, so both
grading runs produce the same file.
"""

from __future__ import annotations

import hashlib
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = HERE / "entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1048576
SIDE = 1024


def refuse(why: str) -> None:
    raise SystemExit(f"entry.png is not a valid entry: {why}")


def walk_chunks(data: bytes) -> list[tuple[str, int]]:
    """Return (kind, length) for every chunk, refusing a stream cut short."""
    chunks: list[tuple[str, int]] = []
    cursor = len(PNG_SIGNATURE)
    while cursor + 8 <= len(data):
        length = struct.unpack(">I", data[cursor:cursor + 4])[0]
        kind = data[cursor + 4:cursor + 8].decode("latin-1")
        end = cursor + 12 + length
        if end > len(data):
            refuse(f"chunk {kind} runs past the file end")
        chunks.append((kind, length))
        cursor = end
        if kind == "IEND":
            break
    return chunks


def main() -> None:
    blob = IMAGE.read_bytes()
    if len(blob) > BYTE_LIMIT:
        refuse(f"{len(blob)} bytes exceeds {BYTE_LIMIT}")
    if len(blob) < 4096:
        refuse(f"{len(blob)} bytes is too small to be the drawn page")
    if not blob.startswith(PNG_SIGNATURE):
        refuse("no PNG signature")

    width, height, depth, colour = struct.unpack(">IIBB", blob[16:26])
    if depth != 8 or colour not in (2, 6):
        refuse(f"pixels are {depth}-bit colour type {colour}, not 8-bit RGB or RGBA")
    if (width, height) != (SIDE, SIDE):
        refuse(f"frame is {width}x{height}, not {SIDE}x{SIDE}")

    chunks = walk_chunks(blob)
    if not chunks or chunks[0][0] != "IHDR":
        refuse("IHDR is not the first chunk")
    if not any(kind == "IDAT" for kind, _ in chunks):
        refuse("there is no IDAT chunk, so there are no pixels")
    if chunks[-1][0] != "IEND":
        refuse("the file does not end at IEND")
    consumed = len(PNG_SIGNATURE) + sum(12 + length for _, length in chunks)
    if consumed != len(blob):
        refuse(f"{len(blob) - consumed} bytes trail IEND")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.png").write_bytes(blob)
    print(f"wrote entry.png {width}x{height}, {len(blob)} bytes, "
          f"{len(chunks)} chunks, sha256 {hashlib.sha256(blob).hexdigest()}",
          file=sys.stdout)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Measure JSON text without loading or printing its contents."""

from __future__ import annotations

import argparse
import codecs
import json
from pathlib import Path
import sys


def measure(path: Path, encoding: str, chunk_size: int) -> dict[str, object]:
    decoder = codecs.getincrementaldecoder(encoding)(errors="strict")
    byte_count = char_count = line_count = 0
    ended_with_newline = False

    with path.open("rb") as source:
        while chunk := source.read(chunk_size):
            byte_count += len(chunk)
            text = decoder.decode(chunk)
            char_count += len(text)
            line_count += text.count("\n")
            if text:
                ended_with_newline = text.endswith("\n")
        tail = decoder.decode(b"", final=True)
        char_count += len(tail)
        line_count += tail.count("\n")
        if tail:
            ended_with_newline = tail.endswith("\n")

    logical_lines = line_count + (1 if char_count and not ended_with_newline else 0)
    return {
        "path": str(path),
        "bytes": byte_count,
        "characters": char_count,
        "lines": logical_lines,
        "encoding": encoding,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--encoding", default="utf-8-sig")
    parser.add_argument("--chunk-size", type=int, default=1024 * 1024)
    args = parser.parse_args()
    if args.chunk_size < 1:
        parser.error("--chunk-size must be positive")

    status = 0
    for path in args.paths:
        try:
            print(json.dumps(measure(path, args.encoding, args.chunk_size), ensure_ascii=False))
        except (OSError, UnicodeError) as error:
            status = 1
            print(json.dumps({"path": str(path), "error": str(error)}, ensure_ascii=False), file=sys.stderr)
    return status


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Check whether TrueType fonts cover the character contract for a language.

This deliberately has no third-party dependency. It reads cmap formats 0, 4,
and 12 directly, which is enough for the TTFs used by the font-profile POC.
Coverage is a mechanical gate only: a passing font still needs an in-game check
for size, clipping, line wrapping, and visual quality.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path


PUNCTUATION = " !\"'(),-.:;?…–—„“”"
ASCII_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

LANGUAGE_CHARACTERS = {
    "eng": ASCII_LETTERS + PUNCTUATION,
    "bul": "".join(chr(code) for code in range(0x0410, 0x044F + 1)) + "Ѝѝ" + PUNCTUATION,
    "rus": "".join(chr(code) for code in range(0x0410, 0x044F + 1)) + "Ёё" + PUNCTUATION,
    "pt-BR": ASCII_LETTERS + "ÁÀÂÃÉÊÍÓÔÕÚÜÇáàâãéêíóôõúüç" + PUNCTUATION,
}


def u16(data: bytes, offset: int) -> int:
    return struct.unpack_from(">H", data, offset)[0]


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from(">I", data, offset)[0]


def cmap_subtables(data: bytes) -> list[tuple[int, int]]:
    if data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"):
        raise ValueError("Not a supported TrueType/OpenType font")
    count = u16(data, 4)
    cmap_offset = None
    for index in range(count):
        record = 12 + index * 16
        if data[record : record + 4] == b"cmap":
            cmap_offset = u32(data, record + 8)
            break
    if cmap_offset is None:
        raise ValueError("Font has no cmap table")

    records = u16(data, cmap_offset + 2)
    output: list[tuple[int, int]] = []
    for index in range(records):
        record = cmap_offset + 4 + index * 8
        output.append((u16(data, record), cmap_offset + u32(data, record + 4)))
    return output


def maps_codepoint(data: bytes, offset: int, codepoint: int) -> bool:
    fmt = u16(data, offset)
    if fmt == 0:
        return codepoint < 256 and data[offset + 6 + codepoint] != 0
    if fmt == 12:
        groups = u32(data, offset + 12)
        for index in range(groups):
            group = offset + 16 + index * 12
            if u32(data, group) <= codepoint <= u32(data, group + 4):
                return True
        return False
    if fmt != 4 or codepoint > 0xFFFF:
        return False

    segment_count = u16(data, offset + 6) // 2
    end_codes = offset + 14
    start_codes = end_codes + 2 * segment_count + 2
    deltas = start_codes + 2 * segment_count
    range_offsets = deltas + 2 * segment_count
    for index in range(segment_count):
        if not (u16(data, start_codes + 2 * index) <= codepoint <= u16(data, end_codes + 2 * index)):
            continue
        range_offset_address = range_offsets + 2 * index
        range_offset = u16(data, range_offset_address)
        if range_offset == 0:
            return ((codepoint + u16(data, deltas + 2 * index)) & 0xFFFF) != 0
        glyph_address = range_offset_address + range_offset + 2 * (codepoint - u16(data, start_codes + 2 * index))
        if glyph_address + 2 > len(data):
            return False
        glyph = u16(data, glyph_address)
        return glyph != 0
    return False


def inspect_font(path: Path, languages: list[str]) -> dict[str, object]:
    data = path.read_bytes()
    subtables = cmap_subtables(data)
    results: dict[str, object] = {}
    for language in languages:
        characters = sorted(set(LANGUAGE_CHARACTERS[language]), key=ord)
        missing = [char for char in characters if not any(maps_codepoint(data, offset, ord(char)) for _, offset in subtables)]
        results[language] = {
            "required": len(characters),
            "present": len(characters) - len(missing),
            "missing": "".join(missing),
            "passes": not missing,
        }
    return {"font": str(path), "languages": results}


def main() -> int:
    # Windows terminals may still use a legacy code page. Never let a missing
    # Cyrillic glyph abort the audit report itself.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", nargs="+", type=Path)
    parser.add_argument("--language", choices=[*LANGUAGE_CHARACTERS, "all"], default="all")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    languages = list(LANGUAGE_CHARACTERS) if args.language == "all" else [args.language]
    report = [inspect_font(path, languages) for path in args.fonts]
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in report:
            print(row["font"])
            for language, result in row["languages"].items():
                status = "PASS" if result["passes"] else "FAIL"
                print(f"  {language}: {status} ({result['present']}/{result['required']})")
                if result["missing"]:
                    print(f"    missing: {result['missing']}")
    return 0 if all(result["passes"] for row in report for result in row["languages"].values()) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, struct.error) as error:
        print(f"font audit failed: {error}", file=sys.stderr)
        raise SystemExit(2)

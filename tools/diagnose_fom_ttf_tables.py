#!/usr/bin/env python3
"""Compare two TrueType fonts at the table and target-glyph level."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from fontTools.ttLib import TTFont


TARGETS = "ИиЍѝ„“”\""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def table_records(font: TTFont) -> dict[str, dict[str, int]]:
    return {
        tag: {
            "offset": entry.offset,
            "length": entry.length,
            "checksum": entry.checkSum,
        }
        for tag, entry in sorted(font.reader.tables.items())
    }


def simple_fields(table: object, names: tuple[str, ...]) -> dict[str, object]:
    return {name: getattr(table, name, None) for name in names}


def glyph_info(font: TTFont, character: str) -> dict[str, object]:
    cmap = font.getBestCmap()
    codepoint = ord(character)
    name = cmap.get(codepoint)
    if name is None:
        return {"codepoint": f"U+{codepoint:04X}", "mapped": False}

    order = font.getGlyphOrder()
    glyph = font["glyf"][name]
    glyph.recalcBounds(font["glyf"])
    coordinates = None
    if glyph.numberOfContours != 0:
        coordinates, _, _ = glyph.getCoordinates(font["glyf"])
    return {
        "codepoint": f"U+{codepoint:04X}",
        "mapped": True,
        "name": name,
        "index": order.index(name),
        "hmtx": list(font["hmtx"][name]),
        "numberOfContours": glyph.numberOfContours,
        "pointCount": len(coordinates) if coordinates is not None else 0,
        "bbox": [
            getattr(glyph, "xMin", None),
            getattr(glyph, "yMin", None),
            getattr(glyph, "xMax", None),
            getattr(glyph, "yMax", None),
        ],
        "programBytecodeLength": len(glyph.program.getBytecode())
        if hasattr(glyph, "program")
        else 0,
    }


def inspect(path: Path) -> dict[str, object]:
    font = TTFont(path, recalcTimestamp=False, lazy=False)
    loca = list(font["loca"].locations)
    return {
        "path": str(path.resolve()),
        "size": path.stat().st_size,
        "sha256": sha256(path),
        "glyphCount": len(font.getGlyphOrder()),
        "tables": table_records(font),
        "head": simple_fields(
            font["head"],
            (
                "unitsPerEm",
                "indexToLocFormat",
                "checkSumAdjustment",
                "xMin",
                "yMin",
                "xMax",
                "yMax",
            ),
        ),
        "hhea": simple_fields(
            font["hhea"],
            (
                "numberOfHMetrics",
                "advanceWidthMax",
                "minLeftSideBearing",
                "minRightSideBearing",
                "xMaxExtent",
            ),
        ),
        "maxp": simple_fields(
            font["maxp"],
            (
                "numGlyphs",
                "maxPoints",
                "maxContours",
                "maxCompositePoints",
                "maxCompositeContours",
                "maxSizeOfInstructions",
                "maxComponentElements",
                "maxComponentDepth",
            ),
        ),
        "loca": {
            "count": len(loca),
            "monotonic": all(a <= b for a, b in zip(loca, loca[1:])),
            "last": loca[-1],
        },
        "glyphs": {character: glyph_info(font, character) for character in TARGETS},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("fonts", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps([inspect(path) for path in args.fonts], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

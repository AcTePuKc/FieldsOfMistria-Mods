#!/usr/bin/env python3
"""Improve Bulgarian glyphs without changing the proven runtime glyph order."""

from __future__ import annotations

import argparse
import copy
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


TARGET_INDEXES = {"ѝ": 264, "„": 265, "“": 266, "”": 267, "Ѝ": 268}


def copy_glyph(target: TTFont, source: TTFont, character: str) -> None:
    target_name = target.getBestCmap()[ord(character)]
    source_name = source.getBestCmap()[ord(character)]
    target["glyf"][target_name] = copy.deepcopy(source["glyf"][source_name])
    target["hmtx"][target_name] = source["hmtx"][source_name]


def compose_lower_quotes(font: TTFont) -> None:
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    target_name = cmap[ord("„")]
    comma_name = cmap[ord(",")]
    pen = TTGlyphPen(glyph_set)
    for x_offset in (0, 256):
        glyph_set[comma_name].draw(TransformPen(pen, (1, 0, 0, 1, x_offset, 0)))
    font["glyf"][target_name] = pen.glyph()
    font["hmtx"][target_name] = (512, 0)


def copy_ascii_double_quote(font: TTFont, character: str) -> None:
    cmap = font.getBestCmap()
    target_name = cmap[ord(character)]
    source_name = cmap[ord('"')]
    font["glyf"][target_name] = copy.deepcopy(font["glyf"][source_name])
    font["hmtx"][target_name] = font["hmtx"][source_name]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--working", type=Path, required=True)
    parser.add_argument("--improved", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    font = TTFont(args.working, recalcTimestamp=False)
    improved = TTFont(args.improved, recalcTimestamp=False)
    original_order = font.getGlyphOrder().copy()

    copy_glyph(font, improved, "Ѝ")
    copy_glyph(font, improved, "ѝ")
    compose_lower_quotes(font)
    copy_ascii_double_quote(font, "“")
    copy_ascii_double_quote(font, "”")

    if font.getGlyphOrder() != original_order:
        raise RuntimeError("Glyph order changed")
    cmap = font.getBestCmap()
    for character, expected_index in TARGET_INDEXES.items():
        actual_index = original_order.index(cmap[ord(character)])
        if actual_index != expected_index:
            raise RuntimeError(
                f"{character} moved from expected index {expected_index} to {actual_index}"
            )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    font.save(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Prototype: normalize a static TTF's geometry to a shipped reference font."""

from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


def glyph_height(font: TTFont, character: str) -> int:
    cmap = font.getBestCmap()
    glyph_name = cmap.get(ord(character))
    if glyph_name is None:
        raise ValueError(f"Font does not contain {character!r}")
    glyph = font["glyf"][glyph_name]
    if glyph.numberOfContours == 0:
        raise ValueError(f"Glyph {character!r} has no outline")
    glyph.recalcBounds(font["glyf"])
    return glyph.yMax - glyph.yMin


def scale_font(source: Path, output: Path, target_upm: int, target_h: int,
               ascent: int, descent: int, line_gap: int) -> float:
    font = TTFont(source)
    source_h = glyph_height(font, "H")
    scale = target_h / source_h
    glyph_set = font.getGlyphSet()

    for glyph_name in font.getGlyphOrder():
        pen = TTGlyphPen(glyph_set)
        transformed = TransformPen(pen, (scale, 0, 0, scale, 0, 0))
        glyph_set[glyph_name].draw(transformed)
        font["glyf"][glyph_name] = pen.glyph()

    for glyph_name, (advance, lsb) in list(font["hmtx"].metrics.items()):
        font["hmtx"].metrics[glyph_name] = (
            round(advance * scale),
            round(lsb * scale),
        )

    head = font["head"]
    head.unitsPerEm = target_upm
    head.xMin = head.yMin = head.xMax = head.yMax = 0

    hhea = font["hhea"]
    hhea.ascent = ascent
    hhea.descent = descent
    hhea.lineGap = line_gap

    if "OS/2" in font:
        os2 = font["OS/2"]
        os2.sTypoAscender = ascent
        os2.sTypoDescender = descent
        os2.sTypoLineGap = line_gap
        os2.usWinAscent = ascent
        os2.usWinDescent = abs(descent)

    if "post" in font:
        font["post"].underlinePosition = round(font["post"].underlinePosition * scale)
        font["post"].underlineThickness = round(font["post"].underlineThickness * scale)

    font.recalcBBoxes = True
    font.recalcTimestamp = False
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    return scale


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--target-upm", type=int, default=1900)
    parser.add_argument("--target-h", type=int, default=900)
    parser.add_argument("--ascent", type=int, default=1200)
    parser.add_argument("--descent", type=int, default=-200)
    parser.add_argument("--line-gap", type=int, default=0)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite: {args.output}")
    scale = scale_font(
        args.source.resolve(), args.output.resolve(), args.target_upm,
        args.target_h, args.ascent, args.descent, args.line_gap,
    )
    print(f"scale={scale:.6f}")
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

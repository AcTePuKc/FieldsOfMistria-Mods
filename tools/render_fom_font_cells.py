#!/usr/bin/env python3
"""Render small editable previews of Fields of Mistria font glyphs."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("font", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--characters", default="ИиЍѝ„“”")
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(str(args.font), 16)
    cells: list[Image.Image] = []
    for character in args.characters:
        cell = Image.new("1", (11, 14), 0)
        draw = ImageDraw.Draw(cell)
        draw.text((0, 11), character, font=font, fill=1, anchor="ls", stroke_width=0)
        cells.append(cell)
        editable = Image.new("RGBA", cell.size, (0, 0, 0, 0))
        editable.paste((0, 0, 0, 255), mask=cell.convert("L"))
        editable.save(args.output / f"{args.label}-U+{ord(character):04X}.png")

    strip = Image.new("1", (11 * len(cells), 14), 0)
    for index, cell in enumerate(cells):
        strip.paste(cell, (index * 11, 0))
    strip_path = args.output / f"{args.label}-strip.png"
    zoom_path = args.output / f"{args.label}-strip-zoom.png"
    strip.save(strip_path)
    strip.resize((strip.width * 16, strip.height * 16), Image.Resampling.NEAREST).save(
        zoom_path
    )
    print(strip_path)
    print(zoom_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

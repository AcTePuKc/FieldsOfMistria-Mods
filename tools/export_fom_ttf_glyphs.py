#!/usr/bin/env python3
"""Export every mapped glyph from a Mistria TTF as an editable pixel cell."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def render_cell(font: ImageFont.FreeTypeFont, character: str, width: int, height: int, baseline: int) -> Image.Image:
    mask = Image.new("1", (width, height), 0)
    ImageDraw.Draw(mask).text((0, baseline), character, font=font, fill=1, anchor="ls")
    editable = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    editable.paste((255, 255, 255, 255), mask=mask.convert("L"))
    return editable


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--font-size", type=int, default=16)
    parser.add_argument("--cell-width", type=int, default=11)
    parser.add_argument("--cell-height", type=int, default=14)
    parser.add_argument("--baseline", type=int, default=11)
    parser.add_argument("--zoom", type=int, default=16)
    args = parser.parse_args()

    source = args.font.resolve()
    output = args.output.resolve()
    glyph_dir = output / "glyphs"
    zoom_dir = output / "glyphs_zoom"
    glyph_dir.mkdir(parents=True, exist_ok=True)
    zoom_dir.mkdir(parents=True, exist_ok=True)

    ttfont = TTFont(source, recalcTimestamp=False, lazy=False)
    cmap = ttfont.getBestCmap()
    if not cmap:
        raise ValueError("The font has no Unicode cmap")
    glyph_order = ttfont.getGlyphOrder()
    pil_font = ImageFont.truetype(str(source), args.font_size)

    rows: list[dict[str, object]] = []
    rendered: list[tuple[dict[str, object], Image.Image]] = []
    for codepoint, glyph_name in sorted(cmap.items(), key=lambda item: (glyph_order.index(item[1]), item[0])):
        character = chr(codepoint)
        glyph_index = glyph_order.index(glyph_name)
        filename = f"{glyph_index:04d}_U+{codepoint:04X}.png"
        cell = render_cell(pil_font, character, args.cell_width, args.cell_height, args.baseline)
        path = glyph_dir / filename
        cell.save(path)
        cell.resize(
            (args.cell_width * args.zoom, args.cell_height * args.zoom),
            Image.Resampling.NEAREST,
        ).save(zoom_dir / filename)

        glyph = ttfont["glyf"][glyph_name]
        glyph.recalcBounds(ttfont["glyf"])
        row = {
            "character": character,
            "codepoint": f"U+{codepoint:04X}",
            "unicode_name": unicodedata.name(character, "UNNAMED"),
            "glyph_name": glyph_name,
            "glyph_index": glyph_index,
            "filename": filename,
            "image_sha256": sha256_file(path),
            "advance_width": ttfont["hmtx"][glyph_name][0],
            "left_side_bearing": ttfont["hmtx"][glyph_name][1],
            "bbox": [
                getattr(glyph, "xMin", None),
                getattr(glyph, "yMin", None),
                getattr(glyph, "xMax", None),
                getattr(glyph, "yMax", None),
            ],
        }
        rows.append(row)
        rendered.append((row, cell))

    columns = 8
    tile_width = 22 * args.zoom
    tile_height = 19 * args.zoom
    sheet_rows = (len(rendered) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * tile_width, sheet_rows * tile_height), (35, 38, 45, 255))
    draw = ImageDraw.Draw(sheet)
    label_font = ImageFont.load_default()
    for index, (row, cell) in enumerate(rendered):
        column = index % columns
        line = index // columns
        x = column * tile_width
        y = line * tile_height
        preview = cell.resize(
            (args.cell_width * args.zoom, args.cell_height * args.zoom),
            Image.Resampling.NEAREST,
        )
        sheet.alpha_composite(preview, (x, y))
        label = f"{row['glyph_index']:03d} {row['codepoint']}"
        draw.text((x + 2, y + args.cell_height * args.zoom + 2), label, font=label_font, fill=(255, 220, 130, 255))
    sheet.save(output / "contact_sheet.png")

    manifest = {
        "schema_version": 1,
        "source_font": str(source),
        "source_font_sha256": sha256_file(source),
        "source_font_copy": "source-working-font.ttf",
        "font_size": args.font_size,
        "cell_width": args.cell_width,
        "cell_height": args.cell_height,
        "baseline": args.baseline,
        "units_per_em": ttfont["head"].unitsPerEm,
        "units_per_pixel": ttfont["head"].unitsPerEm // args.font_size,
        "glyph_count": len(glyph_order),
        "mapped_glyph_count": len(rows),
        "glyph_order": glyph_order,
        "glyphs": rows,
    }
    (output / "glyph_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    shutil.copy2(source, output / "source-working-font.ttf")
    (output / "README.txt").write_text(
        "Fields of Mistria Bulgarian font editing kit\n"
        "\n"
        "Edit only the original-size PNG files in glyphs/.\n"
        "Each cell is 11x14 pixels; do not resize the canvas.\n"
        "White opaque pixels are the glyph. Transparent pixels are empty.\n"
        "glyphs_zoom/ and contact_sheet.png are previews only.\n"
        "The importer detects changed PNG hashes and leaves every untouched glyph alone.\n"
        "BMFont Studio is not used for the final build because the game loads a TTF, not an .fnt atlas.\n",
        encoding="utf-8",
    )
    print(output)
    print(f"Exported {len(rows)} mapped characters from {len(glyph_order)} glyph slots")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

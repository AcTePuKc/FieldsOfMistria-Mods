#!/usr/bin/env python3
"""Import edited pixel cells into the proven Mistria TTF without reordering glyphs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from PIL import Image


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def opaque_pixels(path: Path) -> list[list[bool]]:
    image = Image.open(path).convert("RGBA")
    return [[image.getpixel((x, y))[3] >= 128 for x in range(image.width)] for y in range(image.height)]


def merged_rectangles(pixels: list[list[bool]]) -> list[tuple[int, int, int, int]]:
    """Return non-overlapping x0,y0,x1,y1 rectangles in image coordinates."""
    active: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    finished: list[tuple[int, int, int, int]] = []
    for y, row in enumerate(pixels):
        runs: list[tuple[int, int]] = []
        x = 0
        while x < len(row):
            if not row[x]:
                x += 1
                continue
            start = x
            while x < len(row) and row[x]:
                x += 1
            runs.append((start, x))

        current = set(runs)
        for run in list(active):
            if run not in current:
                finished.append(active.pop(run))
        for run in runs:
            if run in active:
                x0, y0, x1, _ = active[run]
                active[run] = (x0, y0, x1, y + 1)
            else:
                active[run] = (run[0], y, run[1], y + 1)
    finished.extend(active.values())
    return finished


def glyph_from_png(path: Path, glyph_set: object, baseline: int, units_per_pixel: int):
    pixels = opaque_pixels(path)
    pen = TTGlyphPen(glyph_set)
    for x0, image_y0, x1, image_y1 in merged_rectangles(pixels):
        font_x0 = x0 * units_per_pixel
        font_x1 = x1 * units_per_pixel
        font_y0 = (baseline - image_y1) * units_per_pixel
        font_y1 = (baseline - image_y0) * units_per_pixel
        # Clockwise contours, matching the source Birdseed glyph orientation.
        pen.moveTo((font_x0, font_y0))
        pen.lineTo((font_x0, font_y1))
        pen.lineTo((font_x1, font_y1))
        pen.lineTo((font_x1, font_y0))
        pen.closePath()
    return pen.glyph()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--characters",
        help="Optional exact characters to import; otherwise all PNGs whose hashes changed are imported.",
    )
    args = parser.parse_args()

    kit = args.kit.resolve()
    manifest = json.loads((kit / "glyph_manifest.json").read_text(encoding="utf-8-sig"))
    source = kit / manifest["source_font_copy"]
    if sha256_file(source) != manifest["source_font_sha256"]:
        raise RuntimeError("The kit's source TTF no longer matches its recorded SHA-256")

    selected = set(args.characters) if args.characters else None
    changed: list[dict[str, object]] = []
    for row in manifest["glyphs"]:
        path = kit / "glyphs" / row["filename"]
        if selected is not None:
            if row["character"] in selected:
                changed.append(row)
        elif sha256_file(path) != row["image_sha256"]:
            changed.append(row)
    if not changed:
        raise RuntimeError("No edited glyph PNGs were detected")

    font = TTFont(source, recalcTimestamp=False, lazy=False)
    original_order = font.getGlyphOrder().copy()
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    expected_size = (manifest["cell_width"], manifest["cell_height"])
    for row in changed:
        path = kit / "glyphs" / row["filename"]
        with Image.open(path) as image:
            if image.size != expected_size:
                raise ValueError(f"{path.name} is {image.size}, expected {expected_size}")
        name = row["glyph_name"]
        if original_order[row["glyph_index"]] != name:
            raise RuntimeError(f"Glyph index mismatch for {row['codepoint']}")
        font["glyf"][name] = glyph_from_png(
            path,
            glyph_set,
            manifest["baseline"],
            manifest["units_per_pixel"],
        )
        # Preserve the proven metrics by default. Candidate kits may explicitly
        # copy metrics from a visually equivalent glyph (for example Ѝ <- И),
        # or provide exact overrides for newly designed punctuation.
        metric_source_character = row.get("metric_source_character")
        if metric_source_character:
            metric_source_name = cmap.get(ord(metric_source_character))
            if metric_source_name is None:
                raise RuntimeError(
                    f"Metric source {metric_source_character!r} is missing from the font cmap"
                )
            advance_width, left_side_bearing = font["hmtx"][metric_source_name]
        else:
            advance_width = row.get("advance_width_override", row["advance_width"])
            left_side_bearing = row.get(
                "left_side_bearing_override", row["left_side_bearing"]
            )
        font["hmtx"][name] = (advance_width, left_side_bearing)

    if font.getGlyphOrder() != original_order:
        raise RuntimeError("Glyph order changed during import")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    font.save(args.output)

    check = TTFont(args.output, recalcTimestamp=False, lazy=False)
    if check.getGlyphOrder() != original_order:
        raise RuntimeError("Saved TTF changed glyph order")
    cmap = check.getBestCmap()
    for row in changed:
        if cmap.get(ord(row["character"])) != row["glyph_name"]:
            raise RuntimeError(f"Saved TTF lost mapping for {row['codepoint']}")

    report = {
        "source_sha256": manifest["source_font_sha256"],
        "output": str(args.output.resolve()),
        "output_sha256": sha256_file(args.output),
        "imported": [
            {
                "character": row["character"],
                "codepoint": row["codepoint"],
                "glyph_index": row["glyph_index"],
                "filename": row["filename"],
            }
            for row in changed
        ],
    }
    args.output.with_suffix(args.output.suffix + ".import-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(args.output)
    print("Imported: " + " ".join(row["codepoint"] for row in changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

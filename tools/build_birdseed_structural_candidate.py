#!/usr/bin/env python3
"""Build Bulgarian Birdseed glyphs while preserving proven glyph structures."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates


CODEPOINTS = {
    "Ѝ": 0x040D,
    "ѝ": 0x045D,
    "„": 0x201E,
    "“": 0x201C,
    "”": 0x201D,
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def set_simple_glyph(glyph, coordinates, endpoints) -> None:
    if len(coordinates) != len(glyph.coordinates):
        raise ValueError(
            f"Point-count mismatch: source has {len(glyph.coordinates)}, "
            f"candidate has {len(coordinates)}"
        )
    if len(endpoints) != glyph.numberOfContours:
        raise ValueError("Contour-count mismatch")
    glyph.coordinates = GlyphCoordinates(coordinates)
    glyph.endPtsOfContours = endpoints
    glyph.flags = bytearray([1] * len(coordinates))
    glyph.program.fromBytecode([])


def l_shape_opening(x0: int, y0: int) -> list[tuple[int, int]]:
    """Two-pixel top width plus a one-pixel lower-left tail."""
    return [
        (x0, y0),
        (x0 + 128, y0),
        (x0 + 256, y0),
        (x0 + 256, y0 + 128),
        (x0 + 256, y0 + 256),
        (x0 + 128, y0 + 256),
        (x0 + 128, y0 + 128),
        (x0, y0 + 128),
    ]


def l_shape_closing(x0: int, y0: int) -> list[tuple[int, int]]:
    """Two-pixel top width plus a one-pixel lower-right tail."""
    return [
        (x0, y0 + 128),
        (x0, y0 + 256),
        (x0 + 128, y0 + 256),
        (x0 + 256, y0 + 256),
        (x0 + 256, y0 + 128),
        (x0 + 256, y0),
        (x0 + 128, y0),
        (x0 + 128, y0 + 128),
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source = args.source.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing font: {output}")

    font = TTFont(
        source,
        recalcBBoxes=False,
        recalcTimestamp=False,
        lazy=False,
    )
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    original_order = font.getGlyphOrder().copy()
    original_head_bbox = (
        font["head"].xMin,
        font["head"].yMin,
        font["head"].xMax,
        font["head"].yMax,
    )
    original_hhea = {
        key: copy.deepcopy(value)
        for key, value in vars(font["hhea"]).items()
        if not key.startswith("_")
    }

    names = {character: cmap[codepoint] for character, codepoint in CODEPOINTS.items()}
    upper_base = glyf[cmap[0x0418]]
    lower_base = glyf[cmap[0x0438]]

    upper_coords = list(upper_base.coordinates) + [
        (256, 1152),
        (384, 1152),
        (512, 896),
        (384, 896),
    ]
    set_simple_glyph(glyf[names["Ѝ"]], upper_coords, [7, 11, 19, 23, 27])

    lower_coords = list(lower_base.coordinates) + [
        (128, 768),
        (128, 896),
        (256, 896),
        (256, 768),
        (256, 640),
        (256, 768),
        (384, 768),
        (384, 640),
    ]
    set_simple_glyph(glyf[names["ѝ"]], lower_coords, [7, 15, 19, 23, 27])

    opening_low = l_shape_opening(0, -128) + l_shape_opening(384, -128)
    opening_high = l_shape_opening(0, 768) + l_shape_opening(384, 768)
    closing_high = l_shape_closing(0, 768) + l_shape_closing(384, 768)
    set_simple_glyph(glyf[names["„"]], opening_low, [7, 15])
    set_simple_glyph(glyf[names["“"]], opening_high, [7, 15])
    set_simple_glyph(glyf[names["”"]], closing_high, [7, 15])

    for name in names.values():
        glyf[name].recalcBounds(glyf)

    font["hmtx"][names["Ѝ"]] = font["hmtx"][cmap[0x0418]]
    font["hmtx"][names["ѝ"]] = font["hmtx"][cmap[0x0438]]
    for character in "„“”":
        font["hmtx"][names[character]] = (768, 0)

    # Keep the proven font-wide metrics. The new glyphs remain inside them.
    (
        font["head"].xMin,
        font["head"].yMin,
        font["head"].xMax,
        font["head"].yMax,
    ) = original_head_bbox
    for key, value in original_hhea.items():
        setattr(font["hhea"], key, value)

    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)

    check = TTFont(output, recalcBBoxes=False, recalcTimestamp=False, lazy=False)
    if check.getGlyphOrder() != original_order:
        raise RuntimeError("Glyph order changed")
    report = {
        "source": str(source),
        "source_sha256": sha256_file(source),
        "output": str(output),
        "output_sha256": sha256_file(output),
        "font_wide_bbox_preserved": original_head_bbox,
        "glyphs": [],
    }
    check_cmap = check.getBestCmap()
    for character, codepoint in CODEPOINTS.items():
        name = check_cmap[codepoint]
        glyph = check["glyf"][name]
        report["glyphs"].append(
            {
                "character": character,
                "codepoint": f"U+{codepoint:04X}",
                "glyph_name": name,
                "glyph_index": original_order.index(name),
                "contours": glyph.numberOfContours,
                "points": len(glyph.coordinates),
                "bbox": [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax],
                "hmtx": list(check["hmtx"][name]),
            }
        )
    output.with_suffix(output.suffix + ".report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(output)
    print("Preserved target structures: 5/28, 5/28, 2/16, 2/16, 2/16")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

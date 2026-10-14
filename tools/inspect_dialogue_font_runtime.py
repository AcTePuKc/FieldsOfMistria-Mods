#!/usr/bin/env python3
"""Inspect the dialogue font glyph mapping and packed runtime atlas frames."""

from __future__ import annotations

import argparse
import hashlib
import io
import re
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image


ANIMATION_ID = "2732a551cafb95cc"
TARGETS = "Ѝѝ„“”"
TARGET_FRAMES = [136, 174, 175, 176, 177]
FRAME_WIDTH = 11
FRAME_HEIGHT = 14


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def atlas_placements(meta: str) -> dict[int, tuple[int, ...]]:
    pattern = re.compile(
        r'texture_ids\s*=\s*\["'
        + re.escape(ANIMATION_ID)
        + r'::(\d+)"\]\s*placement\s*=\s*\[([^]]+)\]',
        re.MULTILINE,
    )
    result: dict[int, tuple[int, ...]] = {}
    for match in pattern.finditer(meta):
        result[int(match.group(1))] = tuple(
            int(value.strip()) for value in match.group(2).split(",")
        )
    return result


def reconstruct_frame(atlas: Image.Image, placement: tuple[int, ...]) -> Image.Image:
    x, y, width, height, frame_width, frame_height, offset_x, offset_y = placement
    frame = Image.new("RGBA", (frame_width, frame_height), (0, 0, 0, 0))
    if width and height:
        frame.alpha_composite(atlas.crop((x, y, x + width, y + height)), (offset_x, offset_y))
    return frame


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("assets_zip", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.assets_zip) as archive:
        atlas_png = archive.read("assets/atlases/UIAtlas.png")
        atlas_meta = archive.read("assets/atlases/UIAtlas.meta.toml").decode("utf-8")
        font_data = archive.read("assets/fonts/fnt_mistria_birdseed_bul.ttf")

    placements = atlas_placements(atlas_meta)
    missing = [index for index in TARGET_FRAMES if index not in placements]
    if missing:
        raise RuntimeError(f"missing packed atlas placements: {missing}")

    atlas = Image.open(io.BytesIO(atlas_png)).convert("RGBA")
    strip = Image.new(
        "RGBA", (FRAME_WIDTH * len(TARGET_FRAMES), FRAME_HEIGHT), (0, 0, 0, 0)
    )
    print(f"assets={args.assets_zip}")
    print(f"UIAtlas.png sha256={sha256(atlas_png)} size={atlas.size}")
    for column, (character, index) in enumerate(zip(TARGETS, TARGET_FRAMES)):
        frame = reconstruct_frame(atlas, placements[index])
        strip.alpha_composite(frame, (column * FRAME_WIDTH, 0))
        pixels = frame.tobytes()
        print(
            f"{character} U+{ord(character):04X} frame={index} "
            f"placement={placements[index]} rgba_sha256={sha256(pixels)}"
        )

    strip_path = args.output / "runtime-dialogue-target-frames.png"
    zoom_path = args.output / "runtime-dialogue-target-frames-zoom.png"
    strip.save(strip_path)
    strip.resize((strip.width * 12, strip.height * 12), Image.Resampling.NEAREST).save(
        zoom_path
    )

    font = TTFont(io.BytesIO(font_data))
    cmap = font.getBestCmap() or {}
    glyph_order = font.getGlyphOrder()
    print(f"font sha256={sha256(font_data)} glyphs={len(glyph_order)}")
    for character in TARGETS:
        glyph_name = cmap.get(ord(character))
        glyph_index = glyph_order.index(glyph_name) if glyph_name in glyph_order else None
        advance = font["hmtx"][glyph_name][0] if glyph_name else None
        print(
            f"{character} U+{ord(character):04X} glyph={glyph_name} "
            f"index={glyph_index} advance={advance}"
        )
    print(f"strip={strip_path}")
    print(f"zoom={zoom_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

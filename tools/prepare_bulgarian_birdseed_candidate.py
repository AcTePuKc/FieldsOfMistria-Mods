#!/usr/bin/env python3
"""Prepare exact-grid Birdseed candidates for Ѝ, ѝ and Bulgarian quotes.

The source И/и masks must come from the Swash renderer used by the game-like
preview tool. Pillow is used only to copy binary pixels and write PNG files;
it does not rasterize the font.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from PIL import Image


TARGETS = "Ѝѝ„“”"


def load_binary_mask(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGBA")
    mask = Image.new("RGBA", image.size, (255, 255, 255, 0))
    source_alpha = image.getchannel("A")
    mask.putalpha(source_alpha.point(lambda value: 255 if value >= 128 else 0))
    return mask


def blank(size: tuple[int, int]) -> Image.Image:
    return Image.new("RGBA", size, (255, 255, 255, 0))


def set_pixels(image: Image.Image, pixels: set[tuple[int, int]]) -> None:
    for x, y in pixels:
        image.putpixel((x, y), (255, 255, 255, 255))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-kit", type=Path, required=True)
    parser.add_argument("--base-reference", type=Path, required=True)
    parser.add_argument("--output-kit", type=Path, required=True)
    args = parser.parse_args()

    source_kit = args.source_kit.resolve()
    base_reference = args.base_reference.resolve()
    output_kit = args.output_kit.resolve()
    glyph_dir = output_kit / "glyphs"
    glyph_dir.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(
        (source_kit / "glyph_manifest.json").read_text(encoding="utf-8-sig")
    )
    width = manifest["cell_width"]
    height = manifest["cell_height"]
    size = (width, height)
    upper_i = load_binary_mask(base_reference / "U+0418-swash-threshold.png")
    lower_i = load_binary_mask(base_reference / "U+0438-swash-threshold.png")
    if upper_i.size != size or lower_i.size != size:
        raise ValueError("Swash base masks do not match the candidate cell size")

    candidates: dict[str, Image.Image] = {
        "Ѝ": upper_i.copy(),
        "ѝ": lower_i.copy(),
        "„": blank(size),
        "“": blank(size),
        "”": blank(size),
    }

    # Grave accents follow the same one-pixel Birdseed rhythm as Й/й while
    # keeping one clear pixel between the accent and the letter body.
    set_pixels(candidates["Ѝ"], {(2, 2), (3, 3)})
    set_pixels(candidates["ѝ"], {(1, 4), (2, 5)})

    # Bulgarian opening quote: two compact comma shapes at the baseline.
    set_pixels(candidates["„"], {(1, 10), (4, 10), (0, 11), (3, 11)})
    # Left and right double quotes use mirrored two-pixel diagonal strokes.
    set_pixels(candidates["“"], {(1, 3), (4, 3), (0, 4), (3, 4)})
    set_pixels(candidates["”"], {(0, 3), (3, 3), (1, 4), (4, 4)})

    by_character = {row["character"]: row for row in manifest["glyphs"]}
    for character in TARGETS:
        row = by_character[character]
        candidates[character].save(glyph_dir / row["filename"], optimize=True)

    by_character["Ѝ"]["metric_source_character"] = "И"
    by_character["ѝ"]["metric_source_character"] = "и"
    for character in "„“”":
        row = by_character[character]
        row["advance_width_override"] = 768  # six pixels at 128 units/pixel
        row["left_side_bearing_override"] = 0

    manifest["candidate"] = {
        "name": "bulgarian-birdseed-v1",
        "characters": TARGETS,
        "rasterizer": "swash 0.2.10",
        "notes": "Exact 128-unit grid; base И/и copied from Swash output.",
    }
    (output_kit / "glyph_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    shutil.copy2(
        source_kit / manifest["source_font_copy"],
        output_kit / manifest["source_font_copy"],
    )

    # Editor-friendly nearest-neighbour overview. This is not a font render.
    scale = 16
    gap = 1
    sheet = Image.new(
        "RGBA",
        ((width + gap) * len(TARGETS) * scale, height * scale),
        (32, 36, 44, 255),
    )
    for index, character in enumerate(TARGETS):
        tile = candidates[character].resize(
            (width * scale, height * scale), Image.Resampling.NEAREST
        )
        sheet.alpha_composite(tile, (index * (width + gap) * scale, 0))
    sheet.save(output_kit / "candidate-grid-preview.png", optimize=True)

    print(output_kit)
    print("Prepared: " + " ".join(f"U+{ord(c):04X}" for c in TARGETS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

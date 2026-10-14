#!/usr/bin/env python3
"""Inventory Bulgarian Birdseed TTF candidates on disk and inside test ZIPs."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont


TARGETS = "Ѝѝ„“”"
FONT_NAME = "fnt_mistria_birdseed_bul.ttf"


def metadata_id(data: bytes | None) -> str | None:
    if not data:
        return None
    match = re.search(rb'\bid\s*=\s*"([^"]+)"', data)
    return match.group(1).decode("ascii") if match else None


def inspect_font(label: str, data: bytes, asset_id: str | None) -> dict[str, object]:
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    cmap = font.getBestCmap() or {}
    order = font.getGlyphOrder()
    glyphs: dict[str, object] = {}
    for character in TARGETS:
        name = cmap.get(ord(character))
        glyph = font["glyf"].get(name) if name else None
        bbox = None
        if glyph is not None:
            try:
                bbox = [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]
            except AttributeError:
                bbox = None
        glyphs[character] = {
            "name": name,
            "index": order.index(name) if name in order else None,
            "advance_lsb": list(font["hmtx"][name]) if name else None,
            "bbox": bbox,
        }
    return {
        "label": label,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "asset_id": asset_id,
        "glyph_count": len(order),
        "head_modified": font["head"].modified,
        "glyphs": glyphs,
    }


def inspect_disk(path: Path) -> dict[str, object]:
    meta = path.with_name(path.name + ".meta.toml")
    if not meta.exists():
        meta = path.with_suffix(".meta.toml")
    return inspect_font(
        str(path), path.read_bytes(), metadata_id(meta.read_bytes() if meta.exists() else None)
    )


def inspect_archive(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith("/" + FONT_NAME):
                continue
            meta_name = name + ".meta.toml"
            if meta_name not in archive.namelist():
                meta_name = name.removesuffix(".ttf") + ".meta.toml"
            meta = archive.read(meta_name) if meta_name in archive.namelist() else None
            rows.append(
                inspect_font(f"{path}!{name}", archive.read(name), metadata_id(meta))
            )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    files: set[Path] = set()
    for root in args.paths:
        if root.is_dir():
            files.update(root.rglob("*.ttf"))
            files.update(root.rglob("*.zip"))
        elif root.is_file():
            files.add(root)

    rows: list[dict[str, object]] = []
    for path in sorted(files):
        if path.name == FONT_NAME or "fnt_mistria_birdseed_bul" in path.name:
            if path.suffix.lower() == ".ttf":
                rows.append(inspect_disk(path))
        elif path.suffix.lower() == ".zip":
            rows.extend(inspect_archive(path))

    payload = json.dumps(rows, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

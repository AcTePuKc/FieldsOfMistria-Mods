#!/usr/bin/env python3
"""Check that every character used in the Bulgarian translation exists in fnt_silver.

The mod forces `fnt_silver` for Bulgarian in all three text roles through
fiddle/ui/text_styles.toml. Any character outside that font's cmap renders as a
missing glyph, so this is a hard gate for new translation content.
"""
from __future__ import annotations

import collections
import pathlib
import sys
import tomllib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_font_language_coverage as afc  # noqa: E402

GAME = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fields of Mistria")
FONT_MEMBER = "assets/fonts/fnt_silver.ttf"
SOURCES = (
    ROOT / "mods/bulgarian-localization/package/localization/translations/bul.meta.toml",
    ROOT / "mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml",
)
SKIP = {
    "\n", "\t", "\r", "\u00a0",
    "<", ">", "/", "$", "=", "[", "]", "{", "}", "^", "@", "%", "\\",
}


def font_bytes() -> bytes:
    cached = ROOT / ".archive/game-fonts/fnt_silver.ttf"
    if cached.exists():
        return cached.read_bytes()
    with zipfile.ZipFile(GAME / "assets.zip") as archive:
        return archive.read(FONT_MEMBER)


def main() -> int:
    data = font_bytes()
    subtables = afc.cmap_subtables(data)

    def covered(char: str) -> bool:
        if char in SKIP:
            return True
        return any(afc.maps_codepoint(data, offset, ord(char)) for _, offset in subtables)

    exit_code = 0
    for path in SOURCES:
        table = tomllib.loads(path.read_text(encoding="utf-8-sig"))["asset_properties"]
        counter: collections.Counter[str] = collections.Counter()
        bad_keys: dict[str, list[str]] = {}
        for key, value in table.items():
            missing = sorted({c for c in value if not covered(c)})
            if missing:
                bad_keys[key] = missing
                counter.update(missing)
        print(f"{path.name}: {len(table)} values, {len(bad_keys)} with missing glyphs")
        if counter:
            print("  missing characters:", " ".join(f"{c!r}({n})" for c, n in counter.most_common()))
            for key, missing in list(bad_keys.items())[:15]:
                print(f"    {key}: {missing}  ->  {table[key][:70]!r}")
            exit_code = 1
        else:
            print("  every non-markup character is present in fnt_silver")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

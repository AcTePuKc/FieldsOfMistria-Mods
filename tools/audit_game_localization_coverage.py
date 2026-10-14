#!/usr/bin/env python3
"""Audit font coverage against the game's actual localization assets.

The game stores each translation as a TOML asset inside ``assets.zip``.  This
tool reads every installed translation, gathers its visible characters, and
checks them against one or more TTF/OTF cmaps.  It deliberately reports CJK
languages separately rather than treating a Latin/Cyrillic font as universal.

For a mod-added language that has not been packed into assets.zip, pass its
TOML file explicitly with ``--translation code=path``.
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
import unicodedata
import zipfile
from pathlib import Path

from audit_font_language_coverage import ASCII_LETTERS, PUNCTUATION, cmap_subtables, maps_codepoint


TRANSLATION_PREFIX = "assets/localization/translations/"
L10N_ENTRY = "assets/localization/l10n.meta.toml"


def visible_characters(value: object) -> set[str]:
    """Collect displayed Unicode characters from nested TOML values."""
    if isinstance(value, str):
        return {char for char in value if not unicodedata.category(char).startswith("C")}
    if isinstance(value, list):
        return set().union(*(visible_characters(item) for item in value))
    if isinstance(value, dict):
        return set().union(*(visible_characters(item) for item in value.values()))
    return set()


def translation_contracts(assets_zip: Path) -> dict[str, set[str]]:
    contracts: dict[str, set[str]] = {"eng": set(ASCII_LETTERS + PUNCTUATION)}
    with zipfile.ZipFile(assets_zip) as archive:
        names = archive.namelist()
        for name in names:
            if not name.startswith(TRANSLATION_PREFIX) or not name.endswith(".meta.toml"):
                continue
            code = name[len(TRANSLATION_PREFIX) : -len(".meta.toml")]
            asset = tomllib.loads(archive.read(name).decode("utf-8"))
            contracts[code] = visible_characters(asset.get("asset_properties", {}))

        # Language-specific pronouns and labels also appear in UI and may not
        # occur in every translation asset.
        if L10N_ENTRY in names:
            l10n = tomllib.loads(archive.read(L10N_ENTRY).decode("utf-8"))
            languages = l10n.get("asset_properties", {}).get("languages", {})
            for code, language_data in languages.items():
                contracts.setdefault(code, set()).update(visible_characters(language_data))
    return contracts


def parse_external_translation(argument: str) -> tuple[str, Path]:
    try:
        code, raw_path = argument.split("=", 1)
    except ValueError as error:
        raise argparse.ArgumentTypeError("use code=path") from error
    path = Path(raw_path)
    if not code or not path.is_file():
        raise argparse.ArgumentTypeError(f"invalid translation: {argument}")
    return code, path


def parse_mod_translation(argument: str) -> tuple[str, Path]:
    try:
        code, raw_path = argument.split("=", 1)
    except ValueError as error:
        raise argparse.ArgumentTypeError("use code=mod.zip") from error
    path = Path(raw_path)
    if not code or not path.is_file():
        raise argparse.ArgumentTypeError(f"invalid mod translation: {argument}")
    return code, path


def missing_characters(font: Path, characters: set[str]) -> list[str]:
    data = font.read_bytes()
    subtables = cmap_subtables(data)
    return [char for char in sorted(characters, key=ord) if not any(maps_codepoint(data, offset, ord(char)) for _, offset in subtables)]


def preview(characters: list[str], limit: int = 32) -> str:
    text = "".join(characters[:limit])
    return text + ("…" if len(characters) > limit else "")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets_zip", type=Path)
    parser.add_argument("fonts", nargs="+", type=Path)
    parser.add_argument("--language", action="append", help="audit only this language code; repeatable")
    parser.add_argument("--translation", action="append", default=[], type=parse_external_translation, metavar="CODE=PATH")
    parser.add_argument("--mod-translation", action="append", default=[], type=parse_mod_translation, metavar="CODE=MOD.ZIP")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    contracts = translation_contracts(args.assets_zip)
    for code, path in args.translation:
        asset = tomllib.loads(path.read_text(encoding="utf-8"))
        contracts[code] = visible_characters(asset.get("asset_properties", {}))
    for code, path in args.mod_translation:
        entry = f"localization/translations/{code}.meta.toml"
        with zipfile.ZipFile(path) as archive:
            asset = tomllib.loads(archive.read(entry).decode("utf-8"))
        contracts[code] = visible_characters(asset.get("asset_properties", {}))
    requested = args.language or sorted(contracts)
    missing_codes = [code for code in requested if code not in contracts]
    if missing_codes:
        parser.error("unknown language code(s): " + ", ".join(missing_codes))

    report = []
    for font in args.fonts:
        languages = {}
        for code in requested:
            missing = missing_characters(font, contracts[code])
            languages[code] = {"required": len(contracts[code]), "missing": "".join(missing), "passes": not missing}
        report.append({"font": str(font), "languages": languages})

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in report:
            print(row["font"])
            for code, result in row["languages"].items():
                status = "PASS" if result["passes"] else "FAIL"
                missing = list(result["missing"])
                print(f"  {code}: {status} ({result['required'] - len(missing)}/{result['required']})")
                if missing:
                    print(f"    missing {len(missing)}: {preview(missing)}")
    return 0 if all(result["passes"] for row in report for result in row["languages"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

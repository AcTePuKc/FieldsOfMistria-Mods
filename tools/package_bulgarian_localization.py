#!/usr/bin/env python3
"""Create a clean MOMI/AIM package from the generated Bulgarian overlay.

Run this with the release root, `mods/bulgarian-localization/package`. The mod
directory itself also contains a stale `localization/` tree from an older
layout, and packaging that by mistake produces a build with an outdated catalog
and roughly a third of the current translation, so the catalog size is checked
against the batch plan before anything is written.
"""
from __future__ import annotations

import argparse
import json
import tomllib
import zipfile
from pathlib import Path


REQUIRED = {
    "manifest.toml",
    "localization/l10n.meta.toml",
    "localization/source_caches/bul.meta.toml",
    "localization/translations/bul.meta.toml",
    "gml/BulgarianLvlHook.gml",
}
PACKAGE_ROOTS = ("manifest.toml", "animations", "fiddle", "gml", "localization")
PLAN = Path(__file__).resolve().parents[1] / "docs/bg-translation-batch-plan.json"


def catalog_report(root: Path) -> tuple[int, int, int]:
    """Return (catalog keys, translated values, expected catalog keys)."""
    source = tomllib.loads(
        (root / "localization/source_caches/bul.meta.toml").read_text(encoding="utf-8-sig")
    )["asset_properties"]
    translation = tomllib.loads(
        (root / "localization/translations/bul.meta.toml").read_text(encoding="utf-8-sig")
    )["asset_properties"]
    translated = sum(1 for k in translation if k in source and translation[k] != source[k])
    expected = 0
    if PLAN.exists():
        expected = int(json.loads(PLAN.read_text(encoding="utf-8")).get("source_catalog_keys", 0))
    return len(source), translated, expected


def check_catalog(root: Path) -> tuple[int, int]:
    count, translated, expected = catalog_report(root)
    # The historical batch plan describes 1.0.8. The 1.0.9 migration adds
    # 163 keys to that frozen catalog.
    manifest = tomllib.loads((root / "manifest.toml").read_text(encoding="utf-8-sig"))
    if "1.0.9" in manifest.get("description", "") and expected == 44241:
        expected += 163
    if expected and count != expected:
        raise SystemExit(
            f"Refusing to package {root}:\n"
            f"  its source catalog has {count} keys but the expected count is {expected}.\n"
            f"  This usually means the release root is wrong. Pass "
            f"'mods/bulgarian-localization/package', not the mod directory, and regenerate "
            f"the tables with tools/rebuild_bg_package.py first."
        )
    return count, translated


def package_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for relative in PACKAGE_ROOTS:
        item = root / relative
        if item.is_file():
            files.append(item)
        elif item.is_dir():
            files.extend(sorted(path for path in item.rglob("*") if path.is_file()))
        else:
            raise FileNotFoundError(f"Required package input is missing: {item}")
    return files


def validate_archive(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"Unreadable ZIP entry: {bad_member}")
        names = set(archive.namelist())
        missing = REQUIRED - names
        forbidden = sorted(name for name in names if name.startswith(("fonts/", "translation/")))
        if missing or forbidden:
            raise ValueError(f"Missing={sorted(missing)}; forbidden={forbidden}")
        for name in names:
            if name.endswith(".toml"):
                tomllib.loads(archive.read(name).decode("utf-8-sig"))
        return len(names)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mod-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    root = args.mod_root.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing package: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)

    catalog, translated = check_catalog(root)
    files = package_files(root)
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file in files:
            archive.write(file, file.relative_to(root).as_posix())
    count = validate_archive(output)
    print(f"Package verified: {output} ({count} files, {output.stat().st_size} bytes)")
    print(f"  catalog {catalog} keys, {translated} translated "
          f"({100 * translated / max(1, catalog):.1f} %), {catalog - translated} English fallbacks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

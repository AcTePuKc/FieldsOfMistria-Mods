#!/usr/bin/env python3
"""Validate a TTF and prepare the next Bulgarian MOMI font test package."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from datetime import datetime
from pathlib import Path

from fontTools.ttLib import TTFont


PACKAGE_GLOB = "Bulgarian Localization Teaser*.zip"
VERSION_RE = re.compile(r'(?m)^version = "(\d+)\.(\d+)\.(\d+)"\s*$')
FONT_ASSET_ID = "5b46607eb14b1a10"
FONT_STEM = "fnt_mistria_birdseed_bul"
REQUIRED_CHARACTERS = (
    "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ"
    "абвгдежзийклмнопрстуфхцчшщъьюя"
    "Ѝѝ„“”–—…№€0123456789"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument(
        "--mods-dir",
        type=Path,
        default=Path(r"C:\WebStuff\FieldsOfMistria_Mod"),
    )
    parser.add_argument("--size", type=int, default=10)
    parser.add_argument("--line-height", type=int)
    parser.add_argument(
        "--allow-shading",
        choices=("true", "false"),
        default="true",
    )
    parser.add_argument("--multiples-only", action="store_true")
    return parser.parse_args()


def read_package_version(package: Path) -> tuple[int, int, int]:
    with zipfile.ZipFile(package, "r") as archive:
        manifests = [name for name in archive.namelist() if name.endswith("/manifest.toml")]
        if len(manifests) != 1:
            raise ValueError(f"Expected one manifest.toml in {package.name}")
        manifest = archive.read(manifests[0]).decode("utf-8-sig")
        tomllib.loads(manifest)
    match = VERSION_RE.search(manifest)
    if match is None:
        raise ValueError(f"Could not read a semantic version from {package.name}")
    return tuple(map(int, match.groups()))


def validate_font(font_path: Path) -> tuple[str, str]:
    if font_path.suffix.casefold() != ".ttf":
        raise ValueError("The quick tester currently accepts TTF files only.")
    font = TTFont(font_path)
    cmap = font.getBestCmap() or {}
    missing = [char for char in REQUIRED_CHARACTERS if ord(char) not in cmap]
    if missing:
        detail = " ".join(f"{char}(U+{ord(char):04X})" for char in missing)
        raise ValueError(f"Font is missing required Bulgarian characters: {detail}")
    family = font["name"].getDebugName(1) or font_path.stem
    style = font["name"].getDebugName(2) or "Unknown style"
    return family, style


def make_meta(
    size: int,
    line_height: int | None,
    allow_shading: bool,
    multiples_only: bool,
) -> str:
    if size <= 0:
        raise ValueError("Font size must be a positive integer.")
    lines = [
        "[meta_properties]",
        f'id = "{FONT_ASSET_ID}"',
        'asset_kind = "Font"',
        "",
        "[asset_properties]",
        f"minimum_expected_size = {size}",
    ]
    if line_height is not None:
        if line_height <= 0:
            raise ValueError("Line height must be a positive integer.")
        lines.append(f"minimum_expected_line_height = {line_height}")
    if multiples_only:
        lines.append("renders_at_multiples_only = true")
    if not allow_shading:
        lines.append("allow_shading = false")
    return "\n".join(lines) + "\n"


def safe_label(value: str) -> str:
    label = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
    return label or "font"


def main() -> int:
    args = parse_args()
    font_path = args.font.resolve()
    mods_dir = args.mods_dir.resolve()
    if not font_path.is_file():
        raise FileNotFoundError(font_path)
    if not mods_dir.is_dir():
        raise NotADirectoryError(mods_dir)

    family, style = validate_font(font_path)
    packages = sorted(mods_dir.glob(PACKAGE_GLOB))
    if len(packages) != 1:
        names = ", ".join(path.name for path in packages) or "none"
        raise ValueError(
            f"Expected exactly one visible Bulgarian test package; found: {names}"
        )
    source = packages[0]
    major, minor, patch = read_package_version(source)
    version = f"{major}.{minor}.{patch + 1}"
    label = safe_label(f"{family}-{style}")
    output = mods_dir / f"Bulgarian Localization Teaser-{version}-font-{label}.zip"
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")

    private_root = mods_dir / "_private_work"
    archive_dir = private_root / "font-test-history"
    report_dir = private_root / "font-test-reports"
    archive_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    archived_source = archive_dir / source.name
    if archived_source.exists():
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        archived_source = archive_dir / f"{source.stem}-{timestamp}{source.suffix}"
    report_destination = report_dir / f"{output.name}.report.json"
    if report_destination.exists():
        raise FileExistsError(f"Refusing to overwrite {report_destination}")

    meta_text = make_meta(
        args.size,
        line_height=args.line_height,
        allow_shading=args.allow_shading == "true",
        multiples_only=args.multiples_only,
    )
    with tempfile.TemporaryDirectory(prefix="momi-font-test-") as temporary:
        temporary_dir = Path(temporary)
        prepared_font = temporary_dir / f"{FONT_STEM}.ttf"
        prepared_meta = temporary_dir / f"{FONT_STEM}.meta.toml"
        shutil.copy2(font_path, prepared_font)
        prepared_meta.write_text(meta_text, encoding="utf-8")
        tomllib.loads(meta_text)

        builder = Path(__file__).with_name("build_momi_font_test_package.py")
        subprocess.run(
            [
                sys.executable,
                str(builder),
                "--source",
                str(source),
                "--font",
                str(prepared_font),
                "--font-meta",
                str(prepared_meta),
                "--version",
                version,
                "--output",
                str(output),
            ],
            check=True,
        )

    report = output.with_suffix(output.suffix + ".report.json")
    source.replace(archived_source)
    report.replace(report_destination)

    print(f"Font: {family} {style}")
    print("Required Bulgarian glyphs: OK")
    print(f"Asset ID reused: {FONT_ASSET_ID}")
    print(f"Version: {version}")
    print(f"Size hint: {args.size}")
    print(f"Line-height hint: {args.line_height if args.line_height is not None else 'omitted'}")
    print(f"Allow shading: {args.allow_shading}")
    print(f"Multiples only: {args.multiples_only}")
    print(f"Package: {output}")
    print(f"Previous package archived: {archived_source}")
    print("Refresh MOMI, then Uninstall and Install before testing in game.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

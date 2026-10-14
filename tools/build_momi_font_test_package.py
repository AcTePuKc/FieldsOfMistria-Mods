#!/usr/bin/env python3
"""Build a MOMI test package by replacing only its font and version."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
import tomllib
import zipfile
from pathlib import Path, PurePosixPath


VERSION_LINE = re.compile(rb'(?m)^version = "[^"]+"\r?$')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized_path(name: str) -> str:
    normalized = str(PurePosixPath(name.replace("\\", "/"))).casefold()
    if normalized.startswith("/") or normalized == ".." or normalized.startswith("../"):
        raise ValueError(f"Unsafe ZIP entry path: {name}")
    return normalized.rstrip("/")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument(
        "--font-meta",
        type=Path,
        help="Optional replacement for the matching Bulgarian font meta TOML.",
    )
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source = args.source.resolve()
    font = args.font.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing package: {output}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        raise ValueError("Version must use MAJOR.MINOR.PATCH format")
    if not zipfile.is_zipfile(source):
        raise ValueError(f"Source is not a readable ZIP: {source}")

    replacement_font = font.read_bytes()
    replacement_font_meta = None
    if args.font_meta is not None:
        font_meta = args.font_meta.resolve()
        replacement_font_meta = font_meta.read_bytes()
        tomllib.loads(replacement_font_meta.decode("utf-8-sig"))
    before: dict[str, str] = {}
    after: dict[str, str] = {}
    changed: list[dict[str, str]] = []

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with zipfile.ZipFile(source, "r") as source_zip:
            bad = source_zip.testzip()
            if bad is not None:
                raise ValueError(f"Source ZIP contains a damaged entry: {bad}")

            entries = source_zip.infolist()
            normalized: dict[str, str] = {}
            for info in entries:
                key = normalized_path(info.filename)
                if key in normalized:
                    raise ValueError(
                        f"Duplicate normalized path: {normalized[key]} and {info.filename}"
                    )
                normalized[key] = info.filename

            manifests = [
                i for i in entries
                if normalized_path(i.filename) in {"manifest.toml", "manifest.toml"}
                or normalized_path(i.filename).endswith("/manifest.toml")
            ]
            fonts = [
                i
                for i in entries
                if normalized_path(i.filename) == "fonts/fnt_mistria_birdseed_bul.ttf"
                or normalized_path(i.filename).endswith("/fonts/fnt_mistria_birdseed_bul.ttf")
            ]
            font_metas = [
                i
                for i in entries
                if normalized_path(i.filename) == "fonts/fnt_mistria_birdseed_bul.meta.toml"
                or normalized_path(i.filename).endswith("/fonts/fnt_mistria_birdseed_bul.meta.toml")
            ]
            if len(manifests) != 1 or len(fonts) != 1 or len(font_metas) != 1:
                raise ValueError(
                    f"Expected one manifest, font and matching font meta; found "
                    f"{len(manifests)}, {len(fonts)} and {len(font_metas)}"
                )
            manifest_name = manifests[0].filename
            font_name = fonts[0].filename
            font_meta_name = font_metas[0].filename

            handle, raw_temp = tempfile.mkstemp(
                prefix=output.stem + ".", suffix=".tmp.zip", dir=output.parent
            )
            os.close(handle)
            temporary_path = Path(raw_temp)

            with zipfile.ZipFile(temporary_path, "w") as target_zip:
                for info in entries:
                    payload = source_zip.read(info.filename)
                    before[info.filename] = sha256(payload)
                    if info.filename == manifest_name:
                        replacement = f'version = "{args.version}"'.encode("utf-8")
                        payload, count = VERSION_LINE.subn(replacement, payload)
                        if count != 1:
                            raise ValueError("Could not replace exactly one manifest version")
                        tomllib.loads(payload.decode("utf-8-sig"))
                    elif info.filename == font_name:
                        payload = replacement_font
                    elif (
                        replacement_font_meta is not None
                        and info.filename == font_meta_name
                    ):
                        payload = replacement_font_meta
                    after[info.filename] = sha256(payload)
                    target_zip.writestr(info, payload)

        with temporary_path.open("r+b") as stream:
            stream.flush()
            os.fsync(stream.fileno())

        with zipfile.ZipFile(temporary_path, "r") as check_zip:
            bad = check_zip.testzip()
            if bad is not None:
                raise ValueError(f"Generated ZIP contains a damaged entry: {bad}")
            output_names = check_zip.namelist()
            if output_names != [entry.filename for entry in entries]:
                raise ValueError("Generated ZIP changed entry order or names")
            tomllib.loads(check_zip.read(manifest_name).decode("utf-8-sig"))
            if check_zip.read(font_name) != replacement_font:
                raise ValueError("Generated ZIP does not contain the requested font")
            if replacement_font_meta is not None:
                installed_meta = check_zip.read(font_meta_name)
                if installed_meta != replacement_font_meta:
                    raise ValueError("Generated ZIP does not contain the requested font meta")
                tomllib.loads(installed_meta.decode("utf-8-sig"))

        for name in before:
            if before[name] != after[name]:
                changed.append(
                    {
                        "entry": name,
                        "before_sha256": before[name],
                        "after_sha256": after[name],
                    }
                )
        expected_changes = {manifest_name}
        if before[font_name] != after[font_name]:
            expected_changes.add(font_name)
        if (
            replacement_font_meta is not None
            and before[font_meta_name] != after[font_meta_name]
        ):
            expected_changes.add(font_meta_name)
        if {row["entry"] for row in changed} != expected_changes:
            raise ValueError(f"Unexpected changed entries: {changed}")

        os.replace(temporary_path, output)
        temporary_path = None
        report = {
            "source": str(source),
            "source_sha256": sha256(source.read_bytes()),
            "output": str(output),
            "output_sha256": sha256(output.read_bytes()),
            "version": args.version,
            "entry_count": len(before),
            "changed_entries": changed,
            "unchanged_entry_count": len(before) - len(changed),
            "validation": {
                "zip_readable": True,
                "duplicate_normalized_paths": 0,
                "manifest_toml_parseable": True,
                "entry_names_and_order_preserved": True,
            },
        }
        report_path = output.with_suffix(output.suffix + ".report.json")
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(output)
        print(report_path)
        return 0
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Rebuild the shipped localization tables from the translation work files.

`translation/work/*.toml` is the source of truth. This script merges them over
the canonical source catalog with `tools/build_bg_overlay.py` and copies the
three generated tables into `mods/bulgarian-localization/package/localization/`,
which is what the release workflow packages.

Without this step the package keeps whatever snapshot was generated last, which
is exactly the failure the project notes warn about ("do not QA the stale
generated package").

Usage:
    python tools/rebuild_bg_package.py            # rebuild and report
    python tools/rebuild_bg_package.py --check    # report only, change nothing
"""
from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
PACKAGE = ROOT / "mods/bulgarian-localization/package/localization"
WORK = ROOT / "mods/bulgarian-localization/translation/work"
SOURCE = PACKAGE / "source_caches/bul.meta.toml"
TABLES = (
    "l10n.meta.toml",
    "source_caches/bul.meta.toml",
    "translations/bul.meta.toml",
)


def load_table(path: pathlib.Path) -> dict[str, str]:
    return tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true",
                        help="Report the difference without writing the package.")
    args = parser.parse_args()

    if not SOURCE.exists():
        print(f"Source catalog is missing: {SOURCE}", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="bg-overlay-") as tmp:
        overlay = pathlib.Path(tmp)
        build = subprocess.run(
            [sys.executable, str(TOOLS / "build_bg_overlay.py"),
             "--source", str(SOURCE), "--work", str(WORK), "--overlay", str(overlay)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(build.stdout.strip() or build.stderr.strip())
        if build.returncode:
            return build.returncode

        source = load_table(SOURCE)
        generated = load_table(overlay / "localization/translations/bul.meta.toml")
        translated = [k for k in generated if k in source and generated[k] != source[k]]
        print(f"  package catalog  : {len(source)} keys")
        print(f"  translated values: {len(translated)}")
        print(f"  english fallback : {len(source) - len(translated)}")

        diffs = []
        for relative in TABLES:
            current = PACKAGE / relative
            new = overlay / "localization" / relative
            if not new.exists():
                print(f"  generated table missing: {relative}", file=sys.stderr)
                return 2
            if not current.exists() or current.read_bytes() != new.read_bytes():
                diffs.append(relative)
        if diffs:
            print("  tables that differ from the package:")
            for relative in diffs:
                print(f"    {relative}")
        else:
            print("  package tables are already up to date")
            return 0

        if args.check:
            print("  --check was requested, so nothing was written")
            return 0

        for relative in TABLES:
            shutil.copyfile(overlay / "localization" / relative, PACKAGE / relative)
            print(f"  updated {relative}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

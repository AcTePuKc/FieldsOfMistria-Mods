"""Check museum collection strings against the tested compact-list UI limits.

The collection list on the right side of each museum wing renders one readable
line.  Bulgarian labels are therefore kept to 22 characters or fewer.  The
description pane wraps normally; descriptions above 88 characters are reported
as warnings for manual in-game review rather than rejected automatically.
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path


NAME_LIMIT = 22
DESCRIPTION_REVIEW_LIMIT = 88


def iter_museum_values(work_dir: Path):
    for path in sorted(work_dir.glob("bul_museum_*.meta.toml")):
        with path.open("rb") as handle:
            properties = tomllib.load(handle).get("asset_properties", {})
        for key, value in properties.items():
            if not isinstance(value, str) or "/sets/" not in key:
                continue
            yield path, key, value


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("mods/bulgarian-localization/translation/work"),
        help="Directory containing Bulgarian museum work TOML files.",
    )
    args = parser.parse_args()

    errors: list[tuple[Path, str, str]] = []
    warnings: list[tuple[Path, str, str]] = []
    checked_names = 0
    checked_descriptions = 0

    for path, key, value in iter_museum_values(args.work_dir):
        length = len(value)
        if key.endswith("/name"):
            checked_names += 1
            if length > NAME_LIMIT:
                errors.append((path, key, value))
        elif key.endswith("/description"):
            checked_descriptions += 1
            if length > DESCRIPTION_REVIEW_LIMIT:
                warnings.append((path, key, value))

    print(
        f"Checked {checked_names} collection names (limit {NAME_LIMIT}) and "
        f"{checked_descriptions} descriptions (manual-review hint {DESCRIPTION_REVIEW_LIMIT})."
    )
    for path, key, value in errors:
        print(f"ERROR {len(value):>3}: {path.name} | {key} = {value!r}")
    for path, key, value in warnings:
        print(f"WARN  {len(value):>3}: {path.name} | {key} = {value!r}")

    if errors:
        print(f"Museum UI check failed: {len(errors)} collection name(s) exceed {NAME_LIMIT} characters.")
        return 1
    print("Museum UI check passed: every collection name fits the 22-character limit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

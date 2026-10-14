"""Export unchanged dialogue rows into small local QA queue TSV files."""

from __future__ import annotations

import argparse
import csv
import re
import tomllib
from pathlib import Path


CHARACTER_RE = re.compile(r"^Conversations/Bank/([^/]+)/")


def load_table(path: Path) -> dict[str, str]:
    data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    return data["asset_properties"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("translation", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("characters", nargs="+")
    args = parser.parse_args()

    source = load_table(args.source)
    translation = load_table(args.translation)
    wanted = set(args.characters)
    groups: dict[tuple[str, str], list[tuple[str, str, str]]] = {}

    for key, source_value in source.items():
        match = CHARACTER_RE.match(key)
        if not match or match.group(1) not in wanted:
            continue
        if translation.get(key) != source_value:
            continue
        parts = key.split("/")
        category = parts[3] if len(parts) > 3 else "misc"
        groups.setdefault((match.group(1), category), []).append(
            (key, source_value, translation.get(key, ""))
        )

    args.output.mkdir(parents=True, exist_ok=True)
    total = 0
    for (character, category), rows in sorted(groups.items()):
        safe_character = re.sub(r"[^A-Za-z0-9]+", "_", character).strip("_").lower()
        safe_category = re.sub(r"[^A-Za-z0-9]+", "_", category).strip("_").lower()
        path = args.output / f"{safe_character}_{safe_category}.tsv"
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("key", "english_source", "current_value"))
            writer.writerows(rows)
        print(f"{path}: {len(rows)} unchanged rows")
        total += len(rows)
    print(f"total={total}")


if __name__ == "__main__":
    main()

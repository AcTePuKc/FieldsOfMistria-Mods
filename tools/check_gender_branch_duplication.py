"""Report Bulgarian gender branches that may repeat avoidable text.

The checker is deliberately advisory.  It recognises a value with exactly one
``<he>``, ``<she>`` and ``<they>`` branch, finds their shared prefix and suffix,
and reports values where that repeated text is substantial.  A report does not
mean the value should be rewritten: moving a shared phrase outside the tags
must still sound natural in Bulgarian and preserve the intended grammar.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path
from typing import Iterator


BRANCH_PATTERN = re.compile(
    r"<he>(?P<he>.*?)</he><she>(?P<she>.*?)</she><they>(?P<they>.*?)</they>",
    re.DOTALL,
)


def iter_strings(value: object, key_prefix: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(value, dict):
        for key, child in value.items():
            next_prefix = f"{key_prefix}/{key}" if key_prefix else str(key)
            yield from iter_strings(child, next_prefix)
    elif isinstance(value, str):
        yield key_prefix, value


def shared_prefix(values: tuple[str, str, str]) -> str:
    prefix_length = 0
    for chars in zip(*values):
        if len(set(chars)) != 1:
            break
        prefix_length += 1
    return values[0][:prefix_length]


def shared_suffix(values: tuple[str, str, str], prefix_length: int) -> str:
    reversed_values = tuple(value[prefix_length:][::-1] for value in values)
    suffix_length = 0
    for chars in zip(*reversed_values):
        if len(set(chars)) != 1:
            break
        suffix_length += 1
    return values[0][len(values[0]) - suffix_length :] if suffix_length else ""


def shorten(text: str, limit: int = 70) -> str:
    compact = text.replace("\n", r"\n")
    return compact if len(compact) <= limit else f"{compact[: limit - 1]}…"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("mods/bulgarian-localization/translation/work"),
        help="Directory containing Bulgarian work TOML files.",
    )
    parser.add_argument(
        "--min-common",
        type=int,
        default=24,
        help="Minimum shared prefix/suffix length before reporting (default: 24).",
    )
    args = parser.parse_args()

    checked = 0
    candidates: list[tuple[Path, str, int, str, str]] = []
    for path in sorted(args.work_dir.glob("*.toml")):
        with path.open("rb") as handle:
            data = tomllib.load(handle)
        for key, value in iter_strings(data):
            matches = list(BRANCH_PATTERN.finditer(value))
            if (
                len(matches) != 1
                or value.count("<he>") != 1
                or value.count("<she>") != 1
                or value.count("<they>") != 1
            ):
                continue
            match = matches[0]
            checked += 1
            branches = (match["he"], match["she"], match["they"])
            prefix = shared_prefix(branches)
            suffix = shared_suffix(branches, len(prefix))
            common_length = len(prefix) + len(suffix)
            if common_length >= args.min_common:
                candidates.append((path, key, common_length, prefix, suffix))

    print(f"Checked {checked} simple he/she/they branch set(s).")
    if not candidates:
        print("No candidates met the shared-text threshold.")
        return 0

    print(f"Manual-review candidates: {len(candidates)}")
    for path, key, common_length, prefix, suffix in candidates:
        print(f"WARN {common_length:>3} shared chars: {path.name} | {key}")
        print(f"  prefix: {shorten(prefix)!r}")
        print(f"  suffix: {shorten(suffix)!r}")
    print("These are suggestions only; do not move text outside tags if it harms Bulgarian grammar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

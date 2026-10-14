#!/usr/bin/env python3
"""Refresh the Starter Kit source cache from one verified game source cache."""
from __future__ import annotations

import argparse
import tomllib
from pathlib import Path


HEADER = """[meta_properties]
id = \"replace-with-a-new-source-cache-asset-id\"
asset_kind = \"L10nSourceCache\"

[asset_properties]
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Verified game source-cache TOML")
    parser.add_argument("target", type=Path, help="Starter Kit xxx.meta.toml to refresh")
    args = parser.parse_args()

    raw = args.source.read_text(encoding="utf-8-sig")
    marker = "[asset_properties]"
    if marker not in raw:
        raise ValueError(f"{args.source}: missing {marker}")
    properties = raw.split(marker, 1)[1].lstrip("\r\n")
    output = HEADER + properties
    parsed = tomllib.loads(output)
    if parsed["meta_properties"]["asset_kind"] != "L10nSourceCache":
        raise ValueError("Generated Starter Kit source cache has the wrong asset kind")
    args.target.parent.mkdir(parents=True, exist_ok=True)
    args.target.write_text(output, encoding="utf-8", newline="\n")
    print(f"Synced {len(parsed['asset_properties'])} source keys to {args.target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

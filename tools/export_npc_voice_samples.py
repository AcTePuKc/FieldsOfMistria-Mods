#!/usr/bin/env python3
"""Write per-NPC reference sheets for authoring character voice notes.

The Bulgarian dialogue banks for most NPCs have not been translated yet, so
there are no Bulgarian examples to imitate. These sheets give each voice-note
author the NPC's own English lines, sampled across every dialogue category, next
to the shipped Russian, French, and Spanish renderings of the same lines. The
official translations are a register reference only: they must not be copied.

Usage:
    python tools/export_npc_voice_samples.py [--per-category 6]
"""
from __future__ import annotations

import argparse
import collections
import pathlib
import random
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "mods/bulgarian-localization/package/localization"
          "/source_caches/bul.meta.toml")
REFERENCES = ROOT / ".archive/references/assets-1.0.4/localization/translations"
EXTRACTED = ROOT / "localization_inspection/extracted/assets/localization/translations"
WORK = ROOT / "mods/bulgarian-localization/translation/work"
OUT = ROOT / ".archive/voice-samples"
LANGS = ("rus", "fra", "spa")
MAX_CHARS = 150


def load(path: pathlib.Path) -> dict[str, str]:
    return tomllib.loads(path.read_text(encoding="utf-8-sig"))["asset_properties"]


def reference_table(language: str) -> dict[str, str]:
    for root in (REFERENCES, EXTRACTED):
        candidate = root / f"{language}.meta.toml"
        if candidate.exists():
            return load(candidate)
    return {}


def clip(text: str) -> str:
    text = text.replace("\n", " / ")
    return text if len(text) <= MAX_CHARS else text[: MAX_CHARS - 1] + "…"


def main() -> int:
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-category", type=int, default=6)
    args = parser.parse_args()

    source = load(SOURCE)
    refs = {language: reference_table(language) for language in LANGS}
    translated_npcs: set[str] = set()
    for path in WORK.glob("*.toml"):
        for key, value in tomllib.loads(path.read_text(encoding="utf-8-sig")).get(
                "asset_properties", {}).items():
            if value != source.get(key) and key.startswith("Conversations/Bank/"):
                translated_npcs.add(key.split("/")[2])

    buckets: dict[str, dict[str, list[str]]] = collections.defaultdict(
        lambda: collections.defaultdict(list))
    for key in source:
        parts = key.split("/")
        if len(parts) > 3 and parts[0] == "Conversations" and parts[1] == "Bank":
            buckets[parts[2]][parts[3]].append(key)

    rng = random.Random(20261014)
    OUT.mkdir(parents=True, exist_ok=True)
    written = 0
    for npc in sorted(buckets):
        categories = buckets[npc]
        total = sum(len(v) for v in categories.values())
        lines = [
            f"# Voice samples: {npc}",
            "",
            f"- English lines in the source catalog: **{total}**",
            f"- categories: {', '.join(sorted(categories))}",
            f"- already translated into Bulgarian: "
            f"{'yes' if npc in translated_npcs else 'no'}",
            "",
            "The English line is the meaning. The Russian, French, and Spanish columns show",
            "how a shipped localization carried the same line: use them for register and",
            "politeness level only, never as the source of meaning or wording.",
            "",
        ]
        for category in sorted(categories):
            keys = sorted(categories[category])
            rng.shuffle(keys)
            sample = keys[: args.per_category]
            lines.append(f"## {category} ({len(keys)} lines)")
            lines.append("")
            for key in sample:
                lines.append(f"- EN: {clip(source[key])}")
                for language in LANGS:
                    value = refs[language].get(key)
                    if value:
                        lines.append(f"  - {language}: {clip(value)}")
            lines.append("")
        path = OUT / f"{npc.lower()}.md"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        written += 1
    print(f"wrote {written} voice sample sheets to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

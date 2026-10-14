#!/usr/bin/env python3
"""Guard the spelling of proper names across the Bulgarian translation.

Bulgarian inflects names at the end, so `Селин` and `Селина` are the same name
and a generic near-match check produces mostly noise. This tool instead checks an
explicit list of approved forms against explicit misspellings that have either
been found in the project or are predictable transliteration slips.

Every hit is a defect: unlike the QA review queues, a wrong name spelling is
never legitimate.
"""
from __future__ import annotations

import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
TRANSLATIONS = ROOT / "mods/bulgarian-localization/package/localization/translations/bul.meta.toml"
SOURCE = ROOT / "mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml"

# approved form -> misspellings that must never appear
NAMES: dict[str, tuple[str, ...]] = {
    "Аделайн": ("Аделин", "Аделина", "Аделаин"),
    "Елси": ("Елзи", "Елис", "Елса"),
    "Ейланд": ("Айланд", "Ейленд", "Айленд"),
    "Калдаръс": ("Калдарус", "Калдарас", "Калдарес"),
    "Джунипър": ("Джунипур", "Джунипър", "Джунипур"),
    "Жозефин": ("Джозефин", "Жозефина", "Джозефина"),
    "Хемлок": ("Хемлък", "Хемлак"),
    "Серидия": ("Серидиа", "Серидя"),
    "Мистрия": ("Мистрия", "Мистрия"),
    "Хейдън": ("Хайдън", "Хейден"),
    "Райс": ("Рийс", "Райъс"),
    "Селин": ("Селине",),
    "Балор": ("Бейлър",),
    "Вален": ("Валън",),
    "Рейна": ("Райна",),
    "Доузи": ("Дози",),
    "Ерол": ("Еръл",),
    "Елси": ("Елзи",),
    "Алдария": ("Алдариа",),
    "Алдарийски": ("Алдариански",),
    "Драконовата заклетница": ("Драконовата заклетница",),
}


def occurrences(text: str, token: str) -> int:
    """Count whole-word Cyrillic matches, so Ейлан is not found inside Ейланд."""
    return len(re.findall(rf"(?<![А-Яа-яЍѝ]){re.escape(token)}(?![А-Яа-яЍѝ])", text))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    source = tomllib.loads(SOURCE.read_text(encoding="utf-8-sig"))["asset_properties"]
    table = tomllib.loads(TRANSLATIONS.read_text(encoding="utf-8-sig"))["asset_properties"]

    problems: list[tuple[str, str, str]] = []
    for approved, wrong in NAMES.items():
        for misspelling in wrong:
            if misspelling == approved:
                continue
            for key, value in table.items():
                if key in source and value != source[key] and occurrences(value, misspelling):
                    problems.append((approved, misspelling, key))

    joined = "\n".join(v for k, v in table.items() if k in source and v != source[k])
    print("approved name occurrences:")
    for name in sorted(NAMES, key=lambda item: -occurrences(joined, item)):
        count = occurrences(joined, name)
        if count:
            print(f"  {name:<26}{count}")

    if not problems:
        print("\nno misspelling of an approved name was found")
        return 0
    print(f"\nmisspellings found: {len(problems)}")
    for approved, misspelling, key in problems[:40]:
        print(f"  {misspelling!r} should be {approved!r} in {key}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

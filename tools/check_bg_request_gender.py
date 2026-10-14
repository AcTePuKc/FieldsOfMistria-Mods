#!/usr/bin/env python3
"""Fail when a fetch request's writer disagrees with their own gender.

Every `quests/fetch_quests/request_for_*` entry is written in the first person by
the resident who wants the item, and the matching objective names that resident
("Bring a Bomb to Seridia."). The objective therefore identifies the speaker, so
any gendered word the description uses about the speaker must agree with that
name. Two review passes each got this wrong in both directions — masculinising
Reina's and Seridia's requests, and feminising Hayden's — so it is checked here
on every gate rather than left to a reader.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = (ROOT / "mods/bulgarian-localization/package/localization"
                  "/source_caches/bul.meta.toml")
DEFAULT_TRANSLATION = (ROOT / "mods/bulgarian-localization/package/localization"
                       "/translations/bul.meta.toml")

FEMALE = {
    "Adeline", "Celine", "Darcy", "Dell", "Elsie", "Henrietta", "Josephine",
    "Juniper", "Maple", "Merri", "Nora", "Reina", "Seridia", "Terithia",
    "Vera", "Zorel",
}
MALE = {
    "Balor", "Caldarus", "Dozy", "Eiland", "Errol", "Hayden", "Hemlock",
    "Holt", "Landen", "Louis", "Luc", "March", "Olric", "Ryis", "Stillwell",
    "Taliferro", "Valen", "Wheedle",
}
MASCULINE = re.compile(
    r"\b(Бих искал|не съм сигурен|не съм намерил|готов съм|искал съм|"
    r"намирал съм|могъл съм|доволен съм|принуден съм|съгласен съм)\b")
FEMININE = re.compile(
    r"\b(Бих искала|не съм сигурна|не съм намерила|готова съм|искала съм|"
    r"намирала съм|могла съм|доволна съм|принудена съм|съгласна съм)\b")
RECIPIENT = re.compile(r"\bto ([A-Z][a-z]+)\.?\s*$")


def check(source_path: pathlib.Path, translation_path: pathlib.Path
          ) -> tuple[int, list[tuple[str, str, str, str]]]:
    source = tomllib.loads(source_path.read_text(encoding="utf-8-sig"))["asset_properties"]
    values = tomllib.loads(translation_path.read_text(encoding="utf-8-sig"))["asset_properties"]
    checked = 0
    problems: list[tuple[str, str, str, str]] = []
    for key in sorted(source):
        if not re.match(r"quests/fetch_quests/request_for_[^/]+/description$", key):
            continue
        objective = key.rsplit("/", 1)[0] + "/stages/0/objective_description"
        if objective not in source or key not in values or values[key] == source[key]:
            continue
        match = RECIPIENT.search(source[objective].strip())
        if not match:
            continue
        speaker = match.group(1)
        if speaker in FEMALE:
            gender, wrong = "female", MASCULINE
        elif speaker in MALE:
            gender, wrong = "male", FEMININE
        else:
            continue
        checked += 1
        for hit in wrong.findall(values[key]):
            problems.append((speaker, gender, hit, key))
    return checked, problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", type=pathlib.Path, default=DEFAULT_SOURCE)
    parser.add_argument("translation", nargs="?", type=pathlib.Path, default=DEFAULT_TRANSLATION)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    checked, problems = check(args.source, args.translation)
    print(f"{checked} fetch requests whose writer the objective names")
    if problems:
        print(f"WRITER GENDER MISMATCHES ({len(problems)}):")
        for speaker, gender, hit, key in problems:
            print(f"  {speaker} is {gender}, but {hit!r} appears in {key}")
        return 1
    print("every request writer's self-reference matches their gender")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Batch tooling for the Bulgarian localization.

Subcommands
-----------
list                  show every planned batch and whether it is done
export BATCH          write .archive/batches/<batch>/ with the agent input bundle
apply BATCH --input F validate an agent JSON result and write the work TOML file
gate                  rebuild the overlay and run the localization QA

The plan itself comes from docs/bg-translation-batch-plan.json, produced by
tools/plan_bg_batches.py. A batch is "applied" when its work file exists in
translation/work/, so no separate state file can drift out of sync.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import tomllib

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import qa_bg_translation as qa  # noqa: E402

PLAN = ROOT / "docs/bg-translation-batch-plan.json"
WORK = ROOT / "mods/bulgarian-localization/translation/work"
SOURCE = ROOT / "mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml"
GLOSSARY = ROOT / "mods/bulgarian-localization/translation/glossary.toml"
RULES = ROOT / "mods/bulgarian-localization/translation/notes/localization_rules.md"
VOICES = ROOT / "mods/bulgarian-localization/translation/notes/character_voices.md"
LETTERS_TABLE = (ROOT / "_private_work/localization-starter-kit/reference/supplements"
                 "/breakup/letters.toml")
GUIDE = ROOT / "mods/bulgarian-localization/translation/notes/batch_agent_guide.md"
BATCH_ROOT = ROOT / ".archive/batches"
PUNCTUATION_ONLY = re.compile(r"^[\s\.\,\!\?\-\u2026'\"]*$")
# Source values that are placeholders or proper names rather than English prose.
# Keeping them byte-identical is deliberate, so they must not fail the
# "unchanged" check. The shipped French, Russian, and Spanish translations keep
# the same values for the brand and song names below.
INTENTIONAL_UNCHANGED_KEYS = {
    "infusions/sure_strike/description",  # the 1.0.8 source value is the literal "blank"
    "misc_local/nintendo",
    "misc_local/play_station",
    "misc_local/xbox",
    "bell_sounds/tsukihotaru/name",       # Japanese track title, kept in romaji
}
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]{3,}")


def load_plan() -> dict:
    return json.loads(PLAN.read_text(encoding="utf-8"))


def load_source() -> dict[str, str]:
    return tomllib.loads(SOURCE.read_text(encoding="utf-8-sig"))["asset_properties"]


def find_batch(plan: dict, batch: str) -> dict:
    wanted = batch
    if not wanted.endswith(".meta.toml"):
        wanted = f"{wanted}.meta.toml"
    for entry in plan["batches"]:
        if entry["work_file"] == wanted or entry["work_file"].removesuffix(".meta.toml") == batch:
            return entry
    raise SystemExit(f"Unknown batch: {batch}")


def work_path(entry: dict) -> pathlib.Path:
    return WORK / entry["work_file"]


def unchanged_is_allowed(key: str, source_value: str) -> bool:
    """True when a value may legitimately stay identical to the English source.

    That covers deliberately kept proper names, punctuation-only strings, and
    strings whose only content is markup such as `[Ari]!`.
    """
    if key in INTENTIONAL_UNCHANGED_KEYS:
        return True
    if PUNCTUATION_ONLY.match(source_value):
        return True
    return bool(PUNCTUATION_ONLY.match(qa.TECHNICAL_TEXT_RE.sub("", source_value)))


def applied_keys(entry: dict) -> set[str]:
    """Keys of this batch that are already handled in its work file.

    A key counts as handled when it is present and either differs from the
    English source or is one of the deliberately unchanged values, so brand
    names and placeholder strings do not make a finished batch look partial.
    """
    path = work_path(entry)
    if not path.exists():
        return set()
    values = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})
    source = load_source()
    handled: set[str] = set()
    for key, value in values.items():
        if key not in source:
            continue
        if value != source[key]:
            handled.add(key)
        elif unchanged_is_allowed(key, source[key]):
            handled.add(key)
    return handled


def cmd_list(args: argparse.Namespace) -> int:
    plan = load_plan()
    source = load_source()
    for wave, label in sorted(plan["waves"].items()):
        entries = [b for b in plan["batches"] if b["wave"] == wave]
        print(f"\n{label}")
        for entry in entries:
            done = applied_keys(entry)
            state = "pending"
            if done:
                state = "done" if len(done) >= entry["keys"] else f"partial {len(done)}/{entry['keys']}"
            path = work_path(entry)
            extra = ""
            if path.exists():
                values = tomllib.loads(path.read_text(encoding="utf-8-sig"))["asset_properties"]
                stale = [k for k in values if k not in source]
                if stale:
                    extra = f"  STALE={len(stale)}"
            print(f"  [{state:<16}] {entry['work_file']:<58}"
                  f"{entry['keys']:>6} keys {entry['chars']:>7} chars{extra}")
    return 0


def glossary_subset(source: dict[str, str], keys: list[str], limit: int = 400) -> list[dict]:
    data = tomllib.loads(GLOSSARY.read_text(encoding="utf-8-sig"))
    terms: list[dict] = []
    for section in ("terms", "names"):
        for term, payload in data.get(section, {}).items():
            if isinstance(payload, dict):
                terms.append({"section": section, "term": term, **payload})
    haystack = " \n ".join(source[k] for k in keys if k in source).lower()
    matched = [t for t in terms if re.search(rf"(?<![a-z]){re.escape(str(t['term']).lower())}(?![a-z])", haystack)]
    matched.sort(key=lambda t: -len(str(t["term"])))
    return matched[:limit]


def npc_names_in_text(keys: list[str], source: dict[str, str], limit: int = 8
                      ) -> list[str]:
    """NPCs whose English name appears in this batch's lines.

    Group scenes and flavour batches are filed by scene rather than by character,
    so the plan extracts no NPCs for them and the bundle reached the translator
    with no voice guidance at all. The names in the text recover that.
    """
    catalog = {k[:-len("/name")]: v for k, v in source.items()
               if k.startswith("npcs/") and k.endswith("/name")}
    if not catalog:
        return []
    joined = "\n".join(source[k] for k in keys if k in source)
    hits: list[tuple[int, str]] = []
    for npc in catalog.values():
        count = len(re.findall(rf"(?<![A-Za-z]){re.escape(npc)}(?![A-Za-z])", joined))
        if count:
            hits.append((count, npc))
    hits.sort(key=lambda item: -item[0])
    return [npc for _, npc in hits[:limit]]


def voice_section(npcs: list[str], limit_chars: int = 4000) -> tuple[str, list[str], list[str]]:
    """Return (notes text, NPCs with notes, NPCs without notes)."""
    if not npcs:
        return "", [], []
    if not VOICES.exists():
        return "", [], list(npcs)
    text = VOICES.read_text(encoding="utf-8")
    blocks = re.split(r"\n(?=## )", text)
    covered: list[str] = []
    missing: list[str] = []
    wanted: list[str] = []
    for npc in npcs:
        match = [b for b in blocks if npc.lower() in b.split("\n")[0].lower()]
        if match:
            covered.append(npc)
            wanted.extend(match)
        else:
            missing.append(npc)
    return "\n".join(wanted)[:limit_chars], covered, missing


def existing_examples(source: dict[str, str], keys: list[str],
                      near_limit: int = 60, wide_limit: int = 60) -> tuple[list, list]:
    """Already-translated lines near this batch.

    Returns (same-area, wider-area) rows. The same-area pool shares the first
    three key segments, so it carries the terminology of the exact set being
    translated. The wider pool shares only the first two segments, which is what
    carries cross-set terminology when the batch covers a whole catalog family
    whose individual sets have not been translated yet.
    """
    near_prefixes = {"/".join(k.split("/")[:3]) for k in keys}
    wide_prefixes = {"/".join(k.split("/")[:2]) for k in keys}
    near: list[tuple[str, str, str]] = []
    wide: list[tuple[str, str, str]] = []
    for path in sorted(WORK.glob("*.toml")):
        values = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})
        for key, value in values.items():
            if key not in source or value == source[key]:
                continue
            prefix3 = "/".join(key.split("/")[:3])
            prefix2 = "/".join(key.split("/")[:2])
            row = (key, source[key], value)
            if prefix3 in near_prefixes:
                near.append(row)
            elif prefix2 in wide_prefixes:
                wide.append(row)
    near.sort()
    wide.sort()
    near = near[:near_limit]
    taken = {row[0] for row in near}
    wide = [row for row in wide if row[0] not in taken][:wide_limit]
    return near, wide


def canonical_names() -> dict[str, str]:
    """English name -> Bulgarian name, taken from every translated `/name` key.

    Dialogue quotes items, locations, and creatures inside `$...$` markers, but
    nothing in the bundle tells a translator what the canonical Bulgarian name
    of that item is. This index supplies it.
    """
    source = load_source()
    index: dict[str, str] = {}
    for path in sorted(WORK.glob("*.toml")):
        values = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})
        for key, value in values.items():
            if not key.endswith("/name") or key not in source or value == source[key]:
                continue
            index.setdefault(source[key], value)
    return index


def referenced_names(keys: list[str], source: dict[str, str]) -> list[tuple[str, str]]:
    """Canonical Bulgarian names for the highlighted spans this batch quotes."""
    index = canonical_names()
    lowered = {name.lower(): bulgarian for name, bulgarian in index.items()}
    wanted: list[str] = []
    for key in keys:
        if key not in source:
            continue
        for match in re.findall(r"\$([^$\r\n]+)\$|=([^=\r\n]+)=", source[key]):
            for candidate in match:
                candidate = candidate.strip()
                if candidate and candidate not in wanted:
                    wanted.append(candidate)
    rows: list[tuple[str, str]] = []
    for name in wanted:
        bulgarian = index.get(name) or lowered.get(name.lower())
        if bulgarian:
            rows.append((name, bulgarian))
    rows.sort()
    return rows


def letter_senders(keys: list[str]) -> list[tuple[str, str]]:
    """Sender of each `letters/` key, from the game's own fiddle table.

    Letters are written in the first person and never name their author, so a
    translator cannot tell whether the writer is a man or a woman. The extracted
    fiddle table carries an `npc` field for every letter, which settles it.
    """
    if not LETTERS_TABLE.exists():
        return []
    table = tomllib.loads(LETTERS_TABLE.read_text(encoding="utf-8-sig"))
    rows: list[tuple[str, str]] = []
    for key in keys:
        if not key.startswith("letters/"):
            continue
        name = key.split("/", 1)[1].split("/")[0]
        entry = table.get(name)
        if isinstance(entry, dict) and entry.get("npc"):
            rows.append((key, str(entry["npc"])))
    return rows


def cmd_export(args: argparse.Namespace) -> int:
    plan = load_plan()
    entry = find_batch(plan, args.batch)
    source = load_source()
    out = BATCH_ROOT / entry["work_file"].removesuffix(".meta.toml")
    out.mkdir(parents=True, exist_ok=True)

    entries = [{"key": k, "source": source[k]} for k in entry["keys_list"] if k in source]
    missing = [k for k in entry["keys_list"] if k not in source]
    payload = {
        "batch": entry["work_file"],
        "wave": entry["wave"],
        "wave_label": plan["waves"][entry["wave"]],
        "kind": entry["kind"],
        "npcs": entry.get("npcs", []),
        "units": entry["units"],
        "keys": len(entries),
        "missing_from_source": missing,
        "entries": entries,
        "output_contract": {
            "file": "output.jsonl",
            "shape": "one JSON object per line: {\"key\": \"<exact key>\", \"value\": \"<Bulgarian value>\"}",
            "rules": [
                "Write one line per key and APPEND as you go, so no work is lost.",
                "Include every key from entries, with the key copied exactly.",
                "Never invent, rename, or omit technical markers: $...$, =...=, [...] , ^...^, @, {} or <he>/<she>/<they>.",
                "Translate the text INSIDE $...$ and =...= markers.",
                "Do not leave English words in a value.",
            ],
        },
    }
    (out / "input.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    terms = glossary_subset(source, entry["keys_list"])
    lines = [f"# Batch {entry['work_file']}", "",
             f"- wave: {plan['waves'][entry['wave']]}",
             f"- keys: {len(entries)}",
             f"- units: {', '.join(entry['units'][:12])}",
             f"- npcs: {', '.join(entry.get('npcs', [])) or '-'}", "",
             "## Glossary terms that occur in this batch", ""]
    for t in terms:
        lines.append(f"- **{t['term']}** -> {t.get('bulgarian','?')}  ({t.get('status','')})")
    if not terms:
        lines.append("- (no glossary term matched; use existing work files for terminology)")
    senders = letter_senders(entry["keys_list"])
    if senders:
        lines += ["", "## Who wrote each letter", "",
                  "Letters are written in the first person and never name their author. This",
                  "is the sender recorded in the game's own letter table. Every gendered word",
                  "the writer uses about themselves must agree with that sender, and any",
                  "gendered word about the player follows the player, not the writer.", ""]
        for key, npc in senders:
            lines.append(f"- `{key}` -> **{npc}**")
    # Prefer the characters the plan filed the batch under, but the plan's own
    # extraction is not always right: the wedding cutscenes are filed under the
    # unit name "Wedding", which is not a character at all. So when none of the
    # planned names has a note, fall back to the names that appear in the lines.
    planned_npcs = list(entry.get("npcs", []))
    voices, covered_voices, missing_voices = voice_section(planned_npcs, limit_chars=9000)
    if not covered_voices:
        derived = npc_names_in_text(entry["keys_list"], source, limit=6)
        if derived:
            voices, covered_voices, missing_voices = voice_section(derived, limit_chars=9000)
    if voices:
        lines += ["", "## Character voice notes", "", voices]
    if missing_voices:
        lines += ["", "## Character voice notes are not written yet", "",
                  "No voice note exists for: **" + ", ".join(missing_voices) + "**.",
                  "",
                  "Derive the register from this batch's own lines, the character's already",
                  "translated lines elsewhere in `translation/work/`, and the official",
                  "French, Russian, and Spanish translations of the same keys. Keep each",
                  "character distinct from the others: an older resident, a younger one, and",
                  "a formal one must not all sound the same. If a character has a verbal habit",
                  "or a nickname in the English, carry it over rather than flattening it.", ""]
    near, wide = existing_examples(source, entry["keys_list"])
    names = referenced_names(entry["keys_list"], source)
    if names:
        lines += ["", "## Canonical names this batch quotes", "",
                  "These English names appear inside `$...$` or `=...=` markers in this",
                  "batch's source lines, and these are their approved Bulgarian forms from",
                  "the shipped catalog. Use them exactly; do not invent a variant.", ""]
        for english, bulgarian in names:
            lines.append(f"- {english} -> **{bulgarian}**")
    multiline = [(k, source[k].count("\n")) for k in entry["keys_list"]
                 if k in source and "\n" in source[k]]
    if multiline:
        lines += ["", "## Multi-line values - preserve the line breaks exactly", "",
                  f"**{len(multiline)} keys** in this batch contain `\\n` in the English source.",
                  "The Bulgarian value must keep at least as many `\\n` as the source, in the",
                  "same positions. Dropping one destroys a paragraph break in the game UI.",
                  "You may add a line break to keep a line short, but never remove one.", ""]
        for key, count in multiline[:80]:
            lines.append(f"- `{key}` - {count} `\\n`")
        if len(multiline) > 80:
            lines.append(f"- ... and {len(multiline) - 80} more")
    if near:
        lines += ["", "## Already translated lines from the same area", ""]
        lines += [f"- `{k}`\n  - EN: {en}\n  - BG: {bg}" for k, en, bg in near]
    if wide:
        lines += ["", "## Already translated lines from the wider catalog", "",
                  "Same top-level area, different set. Follow the established furniture,",
                  "colour, and material wording unless this batch's own source says otherwise.", ""]
        lines += [f"- `{k}`\n  - EN: {en}\n  - BG: {bg}" for k, en, bg in wide]
    lines += ["", "## Full localization rules", "",
              RULES.read_text(encoding="utf-8") if RULES.exists() else "(rules file missing)"]
    if GUIDE.exists():
        lines += ["", "## Batch agent guide", "",
                  "This is the contract for the translation and review passes, including the",
                  "decisions the pilot already settled. Follow it exactly.", "",
                  GUIDE.read_text(encoding="utf-8")]
    (out / "context.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    print(f"exported {entry['work_file']} -> {out}  ({len(entries)} keys)")
    if missing:
        print(f"  WARNING keys missing from source catalog: {len(missing)}")
    return 0


def write_work_file(entry: dict, values: dict[str, str]) -> pathlib.Path:
    slug = entry["work_file"].removesuffix(".meta.toml")
    identifier = "fom-bg-work-" + slug.removeprefix("bul_").replace("_", "-")
    lines = [
        "[meta_properties]",
        f"id = {json.dumps(identifier, ensure_ascii=False)}",
        'asset_kind = "L10nTarget"',
        "",
        "[asset_properties]",
    ]
    lines += [f"{json.dumps(k, ensure_ascii=False)} = {json.dumps(v, ensure_ascii=False)}"
              for k, v in sorted(values.items())]
    path = work_path(entry)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def read_agent_output(path: pathlib.Path) -> dict[str, str]:
    """Accept either one JSON object or an append-friendly JSONL file."""
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        return {}
    try:
        whole = json.loads(text)
    except json.JSONDecodeError:
        whole = None
    if isinstance(whole, dict):
        # A file holding exactly one {"key": ..., "value": ...} row.
        if set(whole) == {"key", "value"} and all(isinstance(v, str) for v in whole.values()):
            return {whole["key"]: whole["value"]}
        result: dict[str, str] = {}
        for key, value in whole.items():
            if isinstance(value, dict) and "key" in value and "value" in value:
                result[str(value["key"])] = str(value["value"])
            else:
                result[str(key)] = str(value)
        return result

    result = {}
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip().rstrip(",")
        if not line or line in ("[", "]"):
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{number}: not valid JSON: {exc}") from exc
        if isinstance(row, dict) and "key" in row and "value" in row:
            result[str(row["key"])] = str(row["value"])
        elif isinstance(row, dict) and len(row) == 1:
            key, value = next(iter(row.items()))
            result[str(key)] = str(value)
        else:
            raise SystemExit(f"{path}:{number}: expected {{\"key\": ..., \"value\": ...}}")
    return result


def validate_values(entry: dict, source: dict[str, str],
                    values: dict[str, str]) -> tuple[list[str], list[str]]:
    """Return (problems, keys not covered). Only checks keys inside the batch."""
    allowed = set(entry["keys_list"])
    problems: list[str] = []
    for key in sorted(set(values) & allowed):
        value = values[key]
        if key not in source:
            problems.append(f"{key}: not in the source catalog")
            continue
        if not value.strip() and key not in qa.INTENTIONAL_EMPTY_KEYS:
            problems.append(f"{key}: empty value")
            continue
        if (value == source[key] and not unchanged_is_allowed(key, source[key])):
            problems.append(f"{key}: unchanged from English source")
            continue
        if (key not in qa.INTENTIONAL_PLACEHOLDER_MISMATCHES
                and not qa.source_tokens_compatible(source[key], value)):
            problems.append(
                f"{key}: token mismatch {dict(qa.tokens(source[key]))} -> {dict(qa.tokens(value))}")
            continue
        source_breaks = source[key].count("\n")
        if value.count("\n") < source_breaks:
            problems.append(
                f"{key}: newline count dropped from {source_breaks} to {value.count(chr(10))}")
            continue
        body = value.rstrip("\n")
        if body != body.strip():
            problems.append(f"{key}: leading or trailing whitespace")
        if "  " in value:
            problems.append(f"{key}: double space")
        if "\t" in value:
            problems.append(f"{key}: tab character")
        if value.count("„") != value.count("“"):
            problems.append(
                f"{key}: unbalanced Bulgarian quotes ({value.count('„')} open, {value.count('“')} close)")
        for quote in ('"', "'"):
            if quote in value and quote not in source[key]:
                problems.append(f"{key}: ASCII quote {quote!r} added")
        if "\u2014" in value:
            problems.append(
                f"{key}: em dash; write the punctuation the reader will see, either a comma "
                f"or three dots, because build_bg_overlay rewrites em dashes silently")
        if "\u2026" in value:
            problems.append(f"{key}: single-character ellipsis; use three dots instead")
    return problems, sorted(allowed - set(values))


def cmd_validate(args: argparse.Namespace) -> int:
    plan = load_plan()
    entry = find_batch(plan, args.batch)
    source = load_source()
    path = work_path(entry)
    if not path.exists():
        print(f"{entry['work_file']} does not exist yet")
        return 1
    values = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})
    extra = sorted(set(values) - set(entry["keys_list"]))
    if extra:
        print(f"  {len(extra)} key(s) present in the file but not in this batch: {extra[:5]}")
    relevant = {k: v for k, v in values.items() if k in set(entry["keys_list"])}
    problems, missing = validate_values(entry, source, relevant)
    print(f"{entry['work_file']}: {len(relevant)}/{entry['keys']} keys present")
    if missing:
        print(f"  missing {len(missing)}: {missing[:5]}")
    for line in problems[:40]:
        print("  -", line)
    if len(problems) > 40:
        print(f"  ... and {len(problems) - 40} more")
    ok = not problems and not extra
    print("RESULT:", "OK" if ok else "PROBLEMS")
    return 0 if ok else 1


def cmd_apply(args: argparse.Namespace) -> int:
    plan = load_plan()
    entry = find_batch(plan, args.batch)
    source = load_source()
    raw = read_agent_output(pathlib.Path(args.input))
    if not raw:
        raise SystemExit("Agent output is empty")
    if not all(isinstance(k, str) and isinstance(v, str) for k, v in raw.items()):
        raise SystemExit("Agent output must map string keys to string values")

    allowed = set(entry["keys_list"])
    unknown = sorted(set(raw) - allowed)
    existing: dict[str, str] = {}
    path = work_path(entry)
    if path.exists():
        existing = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("asset_properties", {})
    values = {**{k: v for k, v in existing.items() if k in allowed},
              **{k: v for k, v in raw.items() if k in allowed}}

    problems, missing = validate_values(entry, source, values)
    if unknown:
        problems.append(f"{len(unknown)} key(s) not in this batch: {unknown[:5]}")
    if problems and not args.force:
        print(f"FAILED validation for {entry['work_file']}:")
        for line in problems[:40]:
            print("  -", line)
        if len(problems) > 40:
            print(f"  ... and {len(problems)-40} more")
        return 1

    path = write_work_file(entry, values)
    print(f"wrote {path}")
    print(f"  keys written: {len(values)}/{entry['keys']}  (missing {len(missing)})")
    if problems and args.force:
        print(f"  forced despite {len(problems)} validation problem(s)")
    if missing:
        (BATCH_ROOT / entry["work_file"].removesuffix(".meta.toml") / "missing.txt").write_text(
            "\n".join(missing) + "\n", encoding="utf-8", newline="\n")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    import subprocess

    overlay = ROOT / ".archive/batch-gate-overlay"
    py = sys.executable
    build = subprocess.run(
        [py, str(TOOLS / "build_bg_overlay.py"),
         "--source", str(SOURCE), "--work", str(WORK), "--overlay", str(overlay)],
        capture_output=True, text=True, encoding="utf-8")
    print(build.stdout.strip() or build.stderr.strip())
    if build.returncode:
        return build.returncode
    report = ROOT / ".archive/batch-gate-qa.json"
    if report.exists():
        report.unlink()
    run = subprocess.run(
        [py, str(TOOLS / "qa_bg_translation.py"),
         str(overlay / "localization/source_caches/bul.meta.toml"),
         str(overlay / "localization/translations/bul.meta.toml"),
         "--json", str(report)],
        capture_output=True, text=True, encoding="utf-8")
    if run.returncode and not report.exists():
        # Without this the gate would read the previous run's report and report
        # its numbers as if they described the current tree.
        print(run.stdout.strip() or run.stderr.strip())
        print("QA step failed and produced no report; refusing to reuse a stale one")
        return 1
    data = json.loads(report.read_text(encoding="utf-8"))
    print("QA status:", data["status"])
    for name in ("missing_keys", "extra_keys", "empty_translations", "placeholder_mismatches",
                 "unsupported_pronoun_tags",
                 "latin_letter_warnings", "semantic_review_candidates", "style_review_candidates",
                 "gender_review_candidates", "participle_gender_candidates",
                 "line_length_warnings"):
        print(f"  {name:<32}{len(data[name]):>6}")
    print(f"  {'translated_entries_checked':<32}{data['translated_entries_checked']:>6}")
    print(f"  {'unchanged_from_source':<32}{len(data['unchanged_from_source']):>6}")

    print()
    fonts = subprocess.run(
        [py, str(TOOLS / "check_bg_font_coverage.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in (fonts.stdout or "").splitlines():
        print(" ", line)
    if fonts.returncode:
        print("  font coverage FAILED - some characters would render as missing glyphs")

    print()
    names = subprocess.run(
        [py, str(TOOLS / "check_bg_names.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in (names.stdout or "").splitlines():
        if line.startswith(("no misspelling", "misspellings found")) or line.startswith("  '"):
            print(" ", line)
    if names.returncode:
        print("  name spelling FAILED - a proper name has more than one spelling")

    print()
    gender = subprocess.run(
        [py, str(TOOLS / "check_bg_request_gender.py"),
         str(overlay / "localization/source_caches/bul.meta.toml"),
         str(overlay / "localization/translations/bul.meta.toml")],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in (gender.stdout or "").splitlines():
        print(" ", line)
    if gender.returncode:
        print("  request writer gender FAILED - a request disagrees with its own writer")

    failures = []
    if run.returncode:
        failures.append("qa_bg_translation")
    if fonts.returncode:
        failures.append("font coverage")
    if names.returncode:
        failures.append("name and signature spelling")
    if gender.returncode:
        failures.append("request writer gender")
    print()
    if failures:
        print(f"GATE: FAIL - {', '.join(failures)}")
    else:
        print("GATE: PASS - every check is clean")
    return max(run.returncode, fonts.returncode, names.returncode, gender.returncode)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")

    export = sub.add_parser("export")
    export.add_argument("batch")
    export.set_defaults(func=cmd_export)

    apply = sub.add_parser("apply")
    apply.add_argument("batch")
    apply.add_argument("--input", required=True)
    apply.add_argument("--force", action="store_true")
    apply.set_defaults(func=cmd_apply)

    validate = sub.add_parser("validate")
    validate.add_argument("batch")
    validate.set_defaults(func=cmd_validate)

    gate = sub.add_parser("gate")
    gate.set_defaults(func=cmd_gate)

    args = parser.parse_args()
    if args.command == "list":
        return cmd_list(args)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

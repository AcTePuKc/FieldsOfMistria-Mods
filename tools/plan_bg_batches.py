#!/usr/bin/env python3
"""Generate the Bulgarian localization batch plan (read-only over translation data).

Produces docs/bg-translation-batch-plan.md and .json: a deterministic,
reviewable list of translation batches derived from the current canonical 1.0.8
source catalog and the keys that are still untranslated in translation/work/.

Batches never overlap in keys. A batch is packed from whole "units" (a unit is
the smallest slice that should not be split, such as one NPC dialogue category),
so parallel agents can each own one work file without collisions.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml"
WORK = ROOT / "mods/bulgarian-localization/translation/work"
OUT_MD = ROOT / "docs/bg-translation-batch-plan.md"
OUT_JSON = ROOT / "docs/bg-translation-batch-plan.json"

MAX_BATCH_CHARS = 35_000
TECH = re.compile(r"\$[^$]*\$|=[^=]*=|\[[^\]]*\]|</?(?:he|she|they|else)>")

WAVES = {
    "A": "A — създаване на герой, менюта, уроци, умения, каталози",
    "B": "B — каталози: предмети, същества, места",
    "C": "C — куестове, поща, дъска за заявки, ферма",
    "D": "D — обща, фонова и фестивална реч",
    "E": "E — банки с реплики по персонаж",
    "F": "F — катсцени",
}

# Priority is play-visibility in the first hours, not namespace size.
WAVE_A = ("player_assets", "perks", "misc_local", "ui", "songs", "bell_sounds",
          "festivals", "locations", "dates", "renown", "children", "npcs",
          "museum_wings", "stores", "spells", "dungeons", "cameos",
          "object_prototypes")
WAVE_B = ("items", "infusions", "pets", "ranching")
WAVE_C_NAMESPACES = ("quests", "letters", "misc")
WAVE_C_CONV = ("Conversations/fetch_quests", "Conversations/fetch_quests_follow_ups",
               "Conversations/stillwell_missions",
               "Conversations/stillwell_missions_active_lines",
               "Conversations/tali_challenges",
               "Conversations/tali_challenges_active_lines",
               "Conversations/Threads", "Conversations/crown_quests",
               "Conversations/crown_quests_follow_ups",
               "Conversations/temporary_gift_lines",
               "Conversations/start_day_status")


def unit_of(key: str) -> str:
    p = key.split("/")
    n = len(p)
    if p[0] == "Conversations" and n > 3 and p[1] == "Bank":
        return "/".join(p[:4])          # NPC + dialogue category
    if p[0] == "Conversations" and n > 2:
        return "/".join(p[:2])          # whole dialogue group is one unit
    if p[0] == "Cutscenes" and n > 3:
        return "/".join(p[:4])
    if p[0] == "Cutscenes" and n > 2:
        return "/".join(p[:3])
    if n > 1:
        return "/".join(p[:2])
    return p[0]


def split_unit(name: str, keys: list[str], chars: dict[str, str],
               budget: int) -> list[tuple[str, list[str]]]:
    """Split an oversized unit on its next path segment."""
    if sum(chars[k] for k in keys) <= budget:
        return [(name, keys)]
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for k in keys:
        rest = k[len(name):].lstrip("/")
        groups[name + "/" + (rest.split("/")[0] if "/" in rest else "all")].append(k)
    if len(groups) == 1:
        # Still too big and no finer boundary: split by ordinal chunks.
        ordered = sorted(keys)
        parts = []
        step = max(1, len(ordered) // max(2, -(-sum(chars[k] for k in keys) // budget)))
        for i in range(0, len(ordered), step):
            parts.append((f"{name}#{i // step + 1}", ordered[i:i + step]))
        return parts
    out: list[tuple[str, list[str]]] = []
    for sub, subkeys in groups.items():
        out.extend(split_unit(sub, subkeys, chars, budget))
    return out


def wave_of(name: str) -> str:
    top = name.split("/")[0]
    if name.startswith("Conversations/Bank"):
        return "E"
    if name.startswith(WAVE_C_CONV) or top in WAVE_C_NAMESPACES:
        return "C"
    if name.startswith("Cutscenes"):
        return "F"
    if top in WAVE_A:
        return "A"
    if top in WAVE_B:
        return "B"
    return "D"


def slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
    return s or "misc"


def kind_of(keys: list[str]) -> str:
    suffix = collections.Counter(k.split("/")[-1] for k in keys)
    naming = suffix.get("name", 0) + suffix.get("title", 0) + suffix.get("subject_line", 0)
    if naming / max(1, len(keys)) > 0.6:
        return "catalog"
    if any("/prompts/" in k for k in keys) and len(keys) < 40:
        return "prompts"
    return "prose"


def known_npcs(src: dict[str, str]) -> set[str]:
    """NPCs the source catalog actually has dialogue banks for."""
    names: set[str] = set()
    for key in src:
        parts = key.split("/")
        if len(parts) > 2 and parts[0] == "Conversations" and parts[1] == "Bank":
            names.add(parts[2])
    return names


def npc_of(name: str, known: set[str]) -> list[str]:
    """NPCs whose voice notes belong in the context for this unit."""
    p = name.split("/")
    if len(p) > 2 and p[0] == "Conversations" and p[1] == "Bank":
        return [p[2]]
    if len(p) > 2 and p[0] == "Cutscenes" and p[1] == "Heart Events":
        return [p[2]]
    # Group conversations and festival lines encode the participants in the unit
    # name, for example Adeline_Celine_Reina. Keep only real NPC names, so a
    # suffix such as Post_FNATI or Group_2 is not mistaken for a character.
    if len(p) > 2 and p[0] == "Conversations" and p[1] in (
            "Group Conversations", "Festival Lines"):
        return [part for part in p[2].split("_") if part in known]
    return []


def refresh_npcs() -> int:
    """Recompute only the `npcs` field of an existing plan.

    Batch identity has to stay stable: a batch that has been translated and
    committed must keep its work file name and key list forever, so regenerating
    the plan from the current remaining keys is destructive and only allowed
    with --force.
    """
    if not OUT_JSON.exists():
        print("no plan to refresh", file=sys.stderr)
        return 2
    plan = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    src = tomllib.loads(SRC.read_text(encoding="utf-8-sig"))["asset_properties"]
    known = known_npcs(src)
    changed = 0
    for batch in plan["batches"]:
        names = sorted({n for unit in batch["units"] for n in npc_of(unit, known)})
        if names != batch.get("npcs", []):
            batch["npcs"] = names
            changed += 1
    OUT_JSON.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    print(f"refreshed npcs on {changed} of {len(plan['batches'])} batches")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true",
                        help="Rebuild the plan from the keys that are still untranslated. "
                             "This renumbers batches and drops finished ones.")
    parser.add_argument("--refresh-npcs", action="store_true",
                        help="Only recompute the npcs field of the existing plan.")
    args = parser.parse_args()
    if args.refresh_npcs:
        return refresh_npcs()
    if OUT_JSON.exists() and not args.force:
        print(f"{OUT_JSON} already exists. Batch identity must stay stable, so it will "
              "not be regenerated.\nUse --refresh-npcs to update character names, or "
              "--force to rebuild from the current remaining keys.")
        return 0

    src = tomllib.loads(SRC.read_text(encoding="utf-8-sig"))["asset_properties"]
    work: dict[str, str] = {}
    for f in sorted(WORK.glob("*.toml")):
        work.update(tomllib.loads(f.read_text(encoding="utf-8-sig")).get("asset_properties", {}))
    done = {k for k in work if k in src and work[k] != src[k]}
    chars = {k: len(TECH.sub("", v)) for k, v in src.items()}
    remaining = {k: v for k, v in src.items() if k not in done}

    units: dict[str, list[str]] = collections.defaultdict(list)
    for k in remaining:
        units[unit_of(k)].append(k)

    # Split oversized units, then pack into batches.
    pieces: list[tuple[str, list[str]]] = []
    for name, keys in units.items():
        pieces.extend(split_unit(name, keys, chars, MAX_BATCH_CHARS))

    rows = []
    known = known_npcs(src)
    for name, keys in pieces:
        rows.append({
            "unit": name,
            "wave": wave_of(name),
            "kind": kind_of(keys),
            "npcs": npc_of(name, known),
            "keys": len(keys),
            "chars": sum(chars[k] for k in keys),
            "keys_list": sorted(keys),
        })

    def bucket_key(unit_name: str) -> str:
        p = unit_name.split("/")
        if len(p) > 2 and p[0] == "Conversations" and p[1] == "Bank":
            return "dialogue_bank_" + slug(p[2])
        if len(p) > 2 and p[0] == "Cutscenes":
            return "cutscene_" + slug("/".join(p[1:3]))
        if len(p) > 1 and p[0] in ("Conversations", "items"):
            return slug("/".join(p[:2]))
        return slug(p[0])

    batches: list[dict] = []
    chars_of_unit: dict[str, int] = {r["unit"]: r["chars"] for r in rows}
    for wave in sorted({r["wave"] for r in rows}):
        buckets: dict[str, list[dict]] = collections.defaultdict(list)
        for r in rows:
            if r["wave"] == wave:
                buckets[bucket_key(r["unit"])].append(r)
        for bucket in sorted(buckets):
            pending = sorted(buckets[bucket], key=lambda r: r["unit"])
            current: list[dict] = []
            current_chars = 0

            def flush() -> None:
                nonlocal current, current_chars
                if not current:
                    return
                batches.append({
                    "wave": wave,
                    "bucket": bucket,
                    "units": [u["unit"] for u in current],
                    "keys": sum(u["keys"] for u in current),
                    "chars": sum(u["chars"] for u in current),
                    "kind": "+".join(sorted({u["kind"] for u in current})),
                    "npcs": sorted({n for u in current for n in u["npcs"]}),
                    "keys_list": sorted(k for u in current for k in u["keys_list"]),
                })
                current, current_chars = [], 0

            for row in pending:
                if current and current_chars + row["chars"] > MAX_BATCH_CHARS:
                    flush()
                current.append(row)
                current_chars += row["chars"]
                if current_chars >= MAX_BATCH_CHARS:
                    flush()
            flush()

    # Merge small same-wave batches so a batch is worth an agent run. Large
    # batches (a whole NPC bank, one item family) stay untouched.
    MIN_BATCH_CHARS = 16_000
    for wave in sorted({b["wave"] for b in batches}):
        sel = [b for b in batches if b["wave"] == wave and b["chars"] < MIN_BATCH_CHARS]
        others = [b for b in batches if not (b["wave"] == wave and b["chars"] < MIN_BATCH_CHARS)]
        if len(sel) < 2:
            continue
        sel.sort(key=lambda b: -b["chars"])
        merged: list[dict] = []
        cur: dict | None = None
        cur_members: list[str] = []

        def close(batch: dict, members: list[str]) -> None:
            if len(members) > 1:
                if all(m.startswith("dialogue_bank_") for m in members):
                    batch["bucket"] = "dialogue_bank_minor_npcs"
                elif all(m.startswith("cutscene_") for m in members):
                    batch["bucket"] = "cutscene_mixed"
                elif all(m.startswith("conversations_") for m in members):
                    batch["bucket"] = "conversations_mixed"
                elif all(m.startswith("items") for m in members):
                    batch["bucket"] = "items_misc"
                else:
                    batch["bucket"] = "catalog_misc"
            merged.append(batch)

        for b in sel:
            if cur is None:
                cur, cur_members = dict(b), [b["bucket"]]
            elif cur["chars"] + b["chars"] <= MAX_BATCH_CHARS:
                cur["units"] += b["units"]
                cur["keys"] += b["keys"]
                cur["chars"] += b["chars"]
                cur["kind"] = "+".join(sorted(set(cur["kind"].split("+")) | set(b["kind"].split("+"))))
                cur["npcs"] = sorted(set(cur["npcs"]) | set(b["npcs"]))
                cur["keys_list"] += b["keys_list"]
                cur_members.append(b["bucket"])
            else:
                close(cur, cur_members)
                cur, cur_members = dict(b), [b["bucket"]]
        if cur is not None:
            close(cur, cur_members)
        batches = others + merged

    # Name each batch from its bucket, numbering only when a bucket repeats.
    counts = collections.Counter(b["bucket"] for b in batches)
    seen: collections.Counter[str] = collections.Counter()
    for b in sorted(batches, key=lambda b: (b["wave"], b["bucket"], -b["chars"])):
        seen[b["bucket"]] += 1
        if counts[b["bucket"]] > 1:
            b["work_file"] = f"bul_{b['bucket']}_{seen[b['bucket']]:02d}.meta.toml"
        else:
            b["work_file"] = f"bul_{b['bucket']}.meta.toml"
    batches.sort(key=lambda b: (b["wave"], b["work_file"]))

    total_keys = sum(b["keys"] for b in batches)
    total_chars = sum(b["chars"] for b in batches)

    L: list[str] = []
    L.append("# План за батчове — българска локализация (source 1.0.8)")
    L.append("")
    L.append("Генериран с `tools/plan_bg_batches.py` от каноничния source catalog и")
    L.append("непреведените ключове в `translation/work/`. Батчовете не се застъпват")
    L.append("по ключове; всеки батч е един нов work файл.")
    L.append("")
    L.append(f"- непреведени ключове: **{total_keys:,}**")
    L.append(f"- знаци източник без технически маркери: **~{total_chars:,}**")
    L.append(f"- батчове: **{len(batches)}** (цел ≤ {MAX_BATCH_CHARS:,} знака на батч)")
    L.append("")
    L.append("Пълният списък с ключове е в `docs/bg-translation-batch-plan.json`.")
    L.append("")
    L.append("## Работен цикъл за всеки батч")
    L.append("")
    L.append("Инструментът е `tools/bg_batch.py`:")
    L.append("")
    L.append("```powershell")
    L.append("python tools/bg_batch.py list                     # състояние на всички батчове")
    L.append("python tools/bg_batch.py export bul_quests_01    # входен пакет в .archive/batches/")
    L.append("python tools/bg_batch.py apply bul_quests_01 --input .archive/batches/bul_quests_01/output.jsonl")
    L.append("python tools/bg_batch.py gate                    # build_bg_overlay + qa_bg_translation")
    L.append("```")
    L.append("")
    L.append("1. `export` пише `input.json` (точните ключове с английския източник) и")
    L.append("   `context.md` (правила, релевантен глосар, гласови бележки, вече преведени")
    L.append("   редове от същата зона).")
    L.append("2. Преводаческият агент пише `output.jsonl` — по един `{key, value}` на ред,")
    L.append("   добавяйки на порции, така че нищо да не се губи.")
    L.append("3. `apply` валидира: ключовете са точно от батча, всички са в source")
    L.append("   каталога, стойностите не са празни, не са равни на английския източник и")
    L.append("   техническите маркери съвпадат. Чак тогава пише work файла.")
    L.append("4. Отделен review агент проверява `they` съгласуване, терминология, глас и")
    L.append("   смисъл, и коригира директно в work файла.")
    L.append("5. `gate` пуска пълния QA върху обединението на `translation/work/`.")
    L.append("")
    L.append("Батчовете не се застъпват по ключове, така че няколко агента могат да")
    L.append("работят паралелно, стига да не пипат чужди work файлове.")
    L.append("")
    L.append("## Обобщение по вълни")
    L.append("")
    L.append("| Вълна | Батчове | Ключове | Знака |")
    L.append("| --- | ---: | ---: | ---: |")
    for wave in sorted({b["wave"] for b in batches}):
        sel = [b for b in batches if b["wave"] == wave]
        L.append(f"| {WAVES[wave]} | {len(sel)} | {sum(b['keys'] for b in sel):,} "
                 f"| {sum(b['chars'] for b in sel):,} |")
    L.append(f"| **Общо** | **{len(batches)}** | **{total_keys:,}** | **{total_chars:,}** |")
    L.append("")
    for wave in sorted({b["wave"] for b in batches}):
        L.append(f"## {WAVES[wave]}")
        L.append("")
        L.append("| # | work файл | ключове | знака | вид | units |")
        L.append("| ---: | --- | ---: | ---: | --- | --- |")
        for i, b in enumerate((x for x in batches if x["wave"] == wave), 1):
            units = ", ".join(b["units"][:2]) + ("…" if len(b["units"]) > 2 else "")
            L.append(f"| {i} | `{b['work_file']}` | {b['keys']:,} | {b['chars']:,} "
                     f"| {b['kind']} | {units} |")
        L.append("")

    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    OUT_JSON.write_text(json.dumps({
        "source_catalog_keys": len(src),
        "translated_keys": len(done),
        "remaining_keys": len(remaining),
        "remaining_chars": total_chars,
        "max_batch_chars": MAX_BATCH_CHARS,
        "waves": WAVES,
        "batches": batches,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    print(f"batches: {len(batches)}  keys: {total_keys:,}  chars: {total_chars:,}")
    for wave in sorted({b["wave"] for b in batches}):
        sel = [b for b in batches if b["wave"] == wave]
        print(f"  {WAVES[wave]}: {len(sel)} batches, "
              f"{sum(b['keys'] for b in sel):,} keys, {sum(b['chars'] for b in sel):,} chars")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

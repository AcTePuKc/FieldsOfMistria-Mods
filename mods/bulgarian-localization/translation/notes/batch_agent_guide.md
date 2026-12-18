# Batch agent guide

The contract for the translation and review agents that work through
`docs/bg-translation-batch-plan.json`. The per-batch input bundle already embeds
the full localization rules, the matching glossary terms, the character voice
notes, the multi-line key list, and already translated lines from the same area.
This file covers what the bundle cannot: how an agent must behave, and the hard
rules the pilot established.

`tools/bg_batch.py` is the only tool an agent needs:

```powershell
python tools/bg_batch.py export <batch>     # writes .archive/batches/<batch>/
python tools/bg_batch.py apply <batch> --input .archive/batches/<batch>/output.jsonl
python tools/bg_batch.py validate <batch>   # re-check a written work file
python tools/bg_batch.py gate               # full QA over every work file
```

## Translator agent

- Reads `input.json` (the exact key list with the English source) and
  `context.md` in full before starting.
- Writes `output.jsonl`, one `{"key": ..., "value": ...}` object per line, and
  **appends in chunks of 80 to 120 keys** so a long run cannot lose work.
- Copies keys verbatim. Never invents, renames, or drops a key.
- Uses the **Canonical names this batch quotes** section for every name that
  appears inside `$...$` or `=...=` in the source. Those are the shipped
  Bulgarian item, location, and festival names; a dialogue line must reuse them
  exactly rather than invent a variant. If a quoted name is missing from that
  section, check the glossary and `grep` the work files before choosing.
- Keeps every technical marker: `$...$`, `=...=`, `[...]`, `^...^`, `@`, `{...}`,
  `%s`, `\n`, and `<he>...</he><she>...</she><they>...</they>`. Text inside
  `$...$` and `=...=` is translated; the markers are not.
- The Bulgarian pronoun profile has only `he`, `she`, and `they`. English source
  may also contain `<it>`, `<none>`, or `<else>` branches; do not copy those
  unreachable branches into Bulgarian values. Preserve technical markers in
  the reachable text, and add a neutral `[Ari]` where the Bulgarian line needs
  the player's name.
- Preserves the line breaks listed in the multi-line section of `context.md`.
  Adding a break to keep a line short is allowed; removing one is not.
- Leaves no English word in a value, except `VRR`, `VSync`, `FPS`,
  `NPC Studio`, brand names, and proper names exactly as the glossary spells them.
- Uses no Latin letters at all. Tier and level numbers are Arabic (`2`, not
  `II`). Damage multipliers use `×` with a Bulgarian decimal comma (`1,25×`).
  Grid sizes keep the `NxN` form (`3x3`).
- Writes Bulgarian quotation marks `„...“`, never em dashes, never ASCII quotes.
  Uses `...` for interrupted speech and keeps `ѝ` where it means "to her".
- Do not use `уау` in Bulgarian dialogue. Translate interjections by their
  function and the speaker's voice, not by a fixed English-to-Bulgarian list.
  Surprise may be `О`, `Еха`, `Леле` or no interjection at all; pain, frustration,
  hesitation and disgust need different wording. Keep an exclamation only when
  it adds something to the line, and vary repeated reactions naturally without
  making a restrained character sound theatrical.
- Adds one grouped `<he>...</he><she>...</she><they>...</they>` token when the
  line addresses the player and Bulgarian needs agreement, with plural
  agreement throughout the `they` branch (ти→ви, си→сте, теб→вас,
  можеш→можете, кажи→кажете). Prefers natural neutral wording when the
  distinction carries no meaning.
- Never adds tokens to `/prompts/` entries just because they contain "ти", and
  never adds tokens to item names or item descriptions. The project has more
  than a thousand translated item descriptions and every one is untokened.
- May let a single grouped token span a whole sentence, including its final `!`
  or `?`. The engine renders exactly one branch, so punctuation inside that
  branch is correct and the reader never sees the others. Splitting one idea
  into two or three groups just to move the punctuation out is worse. The QA
  report flags these as `style_review_candidates` with the reason "sentence
  punctuation inside"; that flag is advisory, not a defect, and reviewers should
  not churn on it.
- Writes nothing outside `.archive/batches/<batch>/`, and deletes its own
  scratch files there when it finishes.

## Review agent

The review pass is not a second translation. It reads the written work file
against the English source and fixes what is wrong.

Checks, in priority order:

1. Meaning against the English source, line by line. Long letters hide dropped
   sentences.
2. Natural Bulgarian. Item descriptions are short, warm, concrete sentences;
   dialogue must sound like the character, not like translated English.
3. Character voice and register against the voice notes in the bundle.
4. Terminology against the glossary, the bundle's already translated lines, and
   `grep` across `translation/work/`.
5. Player-agreement tokens: every line that addresses the player, with plural
   agreement throughout the `they` branch.
6. Line length for anything shown in a narrow menu.
7. Typography and markers.

Rules for the review agent:

- Edits only its own work file. Nothing else, ever.
- Keeps the TOML format: one key per line, unchanged keys, UTF-8 without BOM,
  the same number of values.
- Does not rewrite what is already good. A rewrite must fix a real defect.
- When the official French, Russian, or Spanish translation disagrees with a
  literal reading, check it: those localizations are a register reference, not a
  source of meaning, but a consistent difference across all three is evidence.
- Runs `python tools/bg_batch.py validate <batch>` last and reports the result.
- Writes no scratch file in the repository root. Working files belong in
  `.archive/batches/<batch>/` and are deleted before the agent finishes.
- Reports every correction as before/after, plus anything left for manual
  review.

## Rules the pilot established

Confirm a change against these before proposing it again.

| Rule | Decision and evidence |
| --- | --- |
| Tier and level numbers | Arabic digits. The Spanish localization does the same (`Martillo sincronizado 2`), and the project already uses `Степен 1..6`. |
| Cyrillic lookalike numerals | Rejected. `І` renders like `I`, but `IV` has no acceptable Cyrillic form because `Ѵ` is archaic. |
| Damage and rate multipliers | `×` with a decimal comma: `1,25×`. |
| Grid and area sizes | Plain Latin `x`, no spaces: `3x3`, `3x6`, `6x6`, `1x3`. This is a size, not a product. |
| Hyphens and numeric ranges | Use the plain hyphen-minus (`-`), including for ranges: `1-3 семена`, `1-5-звездни ястия`. The build normalizer converts en dashes (`–`) to `-`; em dashes (`—`) receive separate punctuation cleanup. |
| Written laughs and catchphrases | These are character signatures and must be spelled the same way every time. Hayden's `Gya ha ha!` is **`Га-ха-ха!`**, shouted **`ГА-ХА-ХА!`**. Terithia's `KYA HA HA!` is **`Кя-ха-ха!`**, shouted **`КЯ-ХА-ХА!`**. Juniper's `Oh ho ho ho!` is **`О-хо-хо-хо!`**, shouted **`О-ХО-ХО-ХО!`**. Luc's `Bee fact!` is **`Пчелен факт!`**. Keep the hyphens and match the source's capitals. `tools/check_bg_names.py` enforces all of these. |
| `[fiance]` in the engagement lines | An engine token, exactly like `[Ari]`. **Keep it verbatim in Latin letters**; never translate it to годеник or годеница, because the engine substitutes the partner's name and any Bulgarian inflection around it would break. The shipped French, Russian, and Spanish source caches contain zero occurrences of it, which is what marks it as a 1.0.8 engine addition rather than prose. |
| Times of day | 24-hour with `ч.`: `8pm` becomes `20:00 ч.`. French and Spanish also switch format. |
| Item descriptions | No gender tokens. All translated item descriptions follow this. |
| Pet skin item names | `Облик за любимец: X`. The shipped French, Russian, and Spanish all use a short skin noun. |
| Flying Tome | `летящ фолиант`, not `том`. |
| Fish, bug, and bait rarity | `обикновена / необичайна / рядка / легендарна`. Never `необикновена`. |
| Void materials | `от Бездната` constructions. |
| Voidite | `Безднит`. It is a different item from `Камък от Бездната` (Void Stone). |
| Farm animal sex forms | Prefer the specific noun where Bulgarian has one (крава/бик, патица/паток, кобила/жребец, зайка/заек, овца/овен). Fall back to `женска/мъжка X` only where it does not, as with алпака and капибара. |
| NPC journal job labels | Concise masculine occupational forms, including for women characters. A UI convention, not a dialogue rule. |
| `Alda` versus `Aldarian` | Two different English adjectives, and Bulgarian keeps them apart: `Alda` is **алдийски**, `Aldarian` is **алдарийски**. The shipped Russian translation draws the same line (`Альдийский` against `Альдарийский`). Do not unify them. |
| Dragonsworn equipment names | The craftable `items/` armor uses the indefinite modifier (`Нагръдник на Драконов заклетник`). The `player_assets/` wardrobe entries, which are the armor of Seridia herself, use the definite form (`Нагръдник на Драконовия заклетник`). Both are deliberate. |
| Juniper's laugh | One form per English length: `Oh ho ho ho!` is `О-хо-хо-хо!`, `Oh ho ho!` is `О-хо-хо!`, and the shouted `OH HO HO HO!` is `О-ХО-ХО-ХО!`. Keep the hyphens. |
| Untranslated values | Brand names (`Nintendo`, `PlayStation`, `Xbox`), the Japanese track title `Tsukihotaru`, the placeholder `blank`, and strings that are only markup plus punctuation such as `[Ari]!` stay identical to the source. They are recorded in the validator's allowlist. |
| Hash markers | `#...#` is emphasis. Preserve the markers and translate the payload, exactly like `$...$`. Russian and French both do. |
| `си` plus a participle | A line with `си ходил` fixes the player's gender even when nothing else does. Neutralise it, or branch it: `си ходил` / `си ходила` / `сте ходили`. |
| Multi-line values | Keep at least as many `\n` as the English source, in the same places. Adding a break for width is allowed; removing one is not. |
| Pet skin item names | `Облик за любимец: X`. |

# Bulgarian localization workflow

The game has no separate English source-cache file: cache values are English
strings despite their language filenames. No single official cache contains
every valid key. `tools/prepare_bg_pipeline.py` generates a catalog named for
the target game archive (for example `source_caches/canonical-1.0.8.meta.toml`)
by preferring
`zh-Hans` and adding only keys missing from the other official caches. Value
collisions are recorded in `localization_inspection/source_cache_reconciliation.json`.

The working translation is kept outside generated archive output. The normal
workflow is:

1. Prepare source keys from the current `assets.zip` with
   `tools/prepare_bg_pipeline.py`.
2. Translate only player-facing values in the generated Bulgarian work file.
3. Build a temporary merge from every file in `translation/work/` with
   `tools/build_bg_overlay.py`; do not QA the stale generated package.
4. Run `tools/qa_bg_translation.py` on that temporary merge before packaging.
5. Review uncertain strings and glossary changes manually.
6. Generate `translations/bul.meta.toml` and the matching source cache only
   after QA passes.

## Batch translation workflow

`tools/plan_bg_batches.py` derives a plan of non-overlapping batches from the
source catalog and the keys that are still untranslated in `work/`. The result
is `docs/bg-translation-batch-plan.md` plus a machine-readable
`docs/bg-translation-batch-plan.json`. `tools/bg_batch.py` drives it:

```powershell
python tools/bg_batch.py list                     # batch state
python tools/bg_batch.py export bul_quests_01     # input bundle in .archive/batches/
python tools/bg_batch.py apply bul_quests_01 --input .archive/batches/bul_quests_01/output.jsonl
python tools/bg_batch.py gate                     # build overlay + full QA
```

`export` writes the exact key list with its English source and a context bundle
(rules, matching glossary terms, character-voice notes, already translated lines
from the same area). A translation agent returns one `{"key": ..., "value": ...}`
JSON object per line in `output.jsonl`. `apply` refuses to write a work file
unless every key belongs to the batch, exists in the source catalog, has a
non-empty value that differs from English, and keeps all technical markers
compatible. A separate review agent then checks meaning, voice, terminology and
`they` agreement before the batch is committed.

Batches never share keys, so several agents can translate in parallel as long as
each one writes only its own `work/` file.

## Release package rebuild

`translation/work/*.toml` is the source of truth; the shipped tables under
`package/localization/` are generated from it. After a batch group passes QA,
regenerate them instead of copying by hand:

```powershell
python tools/rebuild_bg_package.py --check   # report the difference only
python tools/rebuild_bg_package.py           # write l10n, source cache, translations
python tools/bg_batch.py gate                # full QA over the merged work files
python tools/aim_check.py                    # installer lint, compile check, seams
```

The full order for a release is: rebuild the package, run the QA gate, run the
AIM check, then package with `tools/package_bulgarian_localization.py`.

## Installer verification

`tools/aim_check.py` runs the AIM installer's own checks against the package
without touching the game: strict GML lint, compile check, and the seam-catalog
check against a pristine archive. It auto-detects a CLI built from the AIM
checkout and the installed 1.0.8 archive, and warns when the CLI build and the
installed AIM framework disagree.

```powershell
python tools/aim_check.py
```

Run it whenever the manifest, a GML hook, or the package layout changes, and
before publishing a release.

The QA tool is intentionally useful before the translation is complete. It
reports exact source fallbacks separately, checks only translated overrides,
and keeps semantic, possible missing-gender, gender-token, punctuation, marker,
and line-length items in separate review sections. The possible missing-gender
section is intentionally broad: it uses English `you/your` as a recall-oriented
signal, excludes prompts, and requires human context review. A typical local
review run is:

```powershell
python tools/build_bg_overlay.py `
  --source mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml `
  --work mods/bulgarian-localization/translation/work `
  --overlay .archive/qa-work-overlay

python tools/qa_bg_translation.py `
  .archive/qa-work-overlay/localization/source_caches/bul.meta.toml `
  .archive/qa-work-overlay/localization/translations/bul.meta.toml `
  --json .archive/qa-work-report.json
```

The QA and overlay tools are project workflow files and must remain tracked on
the `temp-translation` branch so they are available when the branch is later
published. The `.archive` outputs are disposable local reports and are not
uploaded.

Official translations available in the game may be used as secondary clues
when a line's meaning or context is ambiguous, but they may be incomplete or
wrong and must not override the English source. External community mods (for
example, Ukrainian) are not routine references; consult them only for a
specific unresolved question and record that use separately.

Generated source keys, QA reports, extracted assets, archives, and translated
game data are ignored by Git. This directory contains translator-owned work
files for the Bulgarian localization; future Fields of Mistria mods belong in
their own directory under `mods/`.

## Pronoun and grammatical variants

The game supports pronoun selections through `l10n.meta.toml` and conditional
markup inside translated strings. Bulgarian exposes three player-facing
choices because they match the grammatical variants used by the translation:

```toml
they_them = { display = "Те / Тях", macros = ["they"] }
she_her = { display = "Тя / Нея", macros = ["she"] }
he_him = { display = "Той / Него", macros = ["he"] }
```

When a translated sentence requires grammatical agreement, use the matching
tags in the value:

```text
<he>той е готов</he><she>тя е готова</she><they>те са готови</they>
```

These tags are runtime markup and must not be translated, renamed, reordered,
or removed. A source key that contains pronoun variants must retain equivalent
variants in the Bulgarian value, unless the sentence is deliberately
rewritten so that grammatical gender is no longer needed. Existing work files
with gendered player-facing text must be reviewed under this rule during QA.

## Russian localization as a review reference

The Russian localization is a secondary diagnostic reference, not a source of
meaning or style. It uses a separate four-macro system: `p/f/m/n` (plural,
feminine, masculine, and neuter), plus an `all` menu option. Its compact tag
names and five menu choices must not be copied into Bulgarian. Use Russian
entries only to identify dialogue that may need Bulgarian variants, then write
the Bulgarian text from the English source and the scene context.

Prefer neutral Bulgarian wording in UI labels, tutorials, item descriptions,
and system messages when it is natural. Use conditional `he/she/they`
variants in dialogue or other player-facing text when gender agreement
materially changes the sentence. Do not copy Russian wording or assume that
every Russian gender choice is grammatically or stylistically correct for
Bulgarian. Adding a Bulgarian neuter option would require a full audit and
explicit matching branches throughout the pack; it is not a menu-only change.

Pronoun choices are stored per language in each save. When Bulgarian is added
to an existing save, the game initializes its Bulgarian choice from
`default_pronoun`; it does not copy the English choice or infer it from the
character's appearance. Keep the Bulgarian default neutral (`they_them`) and
select `Тя / Нея`, `Той / Него`, or another option in the language settings
when testing a specific variant. Do not add `it`, `all`, or `none` choices
unless the Bulgarian text has been fully audited and tested for them.

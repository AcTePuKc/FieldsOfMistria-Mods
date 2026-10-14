# Release handoff for the publishing agent

Written at the 58.7 % checkpoint. Everything below was verified in this session;
nothing is assumed.

## Read this first

- **The work is on branch `temp-translation`, not on the default branch.** Pushing
  the default branch will publish the old state.
- **The manifests say `version = "0.1.6"`**, in both
  `mods/bulgarian-localization/manifest.toml` and its `package/` copy.
- **Nexus currently shows 0.1.4** (1 September). `release/` holds three 0.1.5
  archives from 2 September plus their changelog and description files, so 0.1.5
  was prepared and apparently never published. Decide whether to publish the
  pending 0.1.5 and then 0.1.6, or to publish 0.1.6 straight over 0.1.4.

## What this release contains

| Figure | Value |
| --- | --- |
| Catalog keys | 44,241 |
| Translated | **25,948 (58.7 %)** |
| English fallback | 18,293 (41.3 %) |
| Batches finished | 31 of 66 |

Translated and reviewed: character creation, menus, tutorials, the whole item and
creature catalog, quests, mail, the request board, farming, festivals, ambient
dialogue, the inn evenings, group conversations, and the dialogue banks of
Eiland, Errol, Elsie, Hemlock, Josephine, Juniper, March (229 of 682 keys),
Adeline, Valen, Caldarus, Reina, Ryis, Balor and Celine.

Still English: most per-character dialogue banks and all cutscenes.

**The description must say the translation is partial**, with English filling the
gaps, and that untranslated lines are readable English rather than blank text.
Nexus users report that as a defect when it is not stated.

## Build and verify the archive

```powershell
$py = "C:\WebStuff\deepseek-harness\.dsh-home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py tools/rebuild_bg_package.py                 # work files -> package/localization
& $py tools/package_bulgarian_localization.py `
    --mod-root mods/bulgarian-localization/package `
    --output .archive/BulgarianLocalization-0.1.6.zip
& $py tools/aim_check.py                          # lint + compile check + seam-check
```

Expected output of the packager: `34 files`, catalog `44241`, translated `25948`,
no forbidden directories. Expected AIM summary: `lint PASS`, `seam-check PASS`.

**Pass the `package/` directory as `--mod-root`.** The mod directory also carries
an obsolete gitignored `localization/` tree with a 43,565-key catalog, and
packaging from it silently produced a build with a third of the translation. The
packager now compares the bundled catalog against the frozen batch plan and
refuses a mismatch, but the correct command above avoids the question.

**Do not reuse `.archive/BulgarianLocalization-0.1.6-1.0.8.zip`.** It was built
earlier in this session at about 31 % coverage and is stale. Rebuild it.

## What changed since 0.1.4

- 25,948 keys now carry Bulgarian text instead of 8,984.
- Compatible with 1.0.8; the catalog was rebuilt against the installed
  `assets.zip` and verified against the frozen plan.
- `fnt_silver` is forced for Bulgarian in `fiddle/ui/text_styles.toml`; font
  coverage is checked on every gate and reports zero missing glyphs.
- The GML hook keeps its `__package_`-prefixed internals and passes the AIM
  seam check against this build (156 seams, 17 fixes, 81 engine files).

## Known limitations worth stating

- 41.3 % of keys fall back to English.
- `docs/translation-qa-ledger.md` lists the open decisions, including the
  deliberate choice not to branch every second-person address on the player's
  pronoun, and the `[fiance]` engine token that stays in Latin on purpose.
- No custom font ships. `fnt_silver` covers every character the translation uses.

## If anything looks broken

`docs/translation-qa-ledger.md` ends with a **Where to resume** section: the
state, the three resume steps, and the list of partly translated batches. The
gate prints a single `GATE: PASS` or `GATE: FAIL` line naming the failing check,
so read that line rather than the eight sections above it.

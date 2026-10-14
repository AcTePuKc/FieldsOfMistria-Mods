# Font Lab action plan

## Purpose

Extend the existing **Font Choices** test package with an internal Font Lab.
The Lab must use Fields of Mistria's actual font renderer, so a font can be
judged by what the game displays rather than by an external approximation.

The first goal is calibration and notes, not a player-facing advanced editor.
The later goal is to promote only proven combinations to a small set of
curated presets.

## Confirmed model

For ordinary game text, the renderer uses a font asset selected in the live
`TEXT_STYLES` mappings for three roles:

```text
standard
popup_description
textbox
```

An imported TTF/OTF asset has its own `.meta.toml` settings:

```toml
minimum_expected_size = <number>
minimum_expected_line_height = <number>
allow_shading = <true|false>
```

The existing experiments prove that changing these values changes the visible
result. They are asset metadata, not runtime properties of `TEXT_STYLES`.
Therefore a running mod cannot safely turn an arbitrary size slider value into
a new font asset. It can only select an asset variant that was packaged before
the game started.

No glyph-editing or font-metric rewrite is part of the first phase. Start with
unmodified, licensed TTF/OTF files. A glyph editor remains a later fallback for
a specific missing character after coverage and outline checks.

## Product shape

Keep Font Lab inside the Font Choices **test package** for now. It will be a
second Settings category below the normal Font Choices category.

### Normal Font Choices

Only approved presets are shown. A preset may map a different proven font
variant to each text role, but players choose one understandable preset.

### Font Lab

The Lab is visible only in test builds. It offers:

1. font family;
2. a named render variant, for example `Compact — 14x12 — shaded` or
   `Tall — 19x14 — shaded`;
3. role target: all three roles together at first, with per-role testing added
   only after the variant workflow is stable;
4. Apply and Save.

The current game language is the language under test. This is deliberate: the
game's own localization and `TEXT_STYLES` paths are then exercised exactly as
players use them. To test another language, switch the game language, reopen
Settings, and use the same Lab category.

The selected variant is stored in the existing private game settings object,
keyed by language, and reapplied at `game.title_entered`. A test can therefore
survive a restart without repeating the selection.

## Why not an unrestricted size slider

The stock Settings API has a usable slider, but an unrestricted slider would
promise behavior the mod cannot provide. Every size/line-height/shading
combination requires a separately packaged TTF/OTF asset with a unique asset
ID. A full grid would duplicate large font files hundreds of times.

The initial UI should therefore use a popup or a discrete, labelled slider of
three to five real variants for the active font. For example:

```text
Compact        14x12, shaded
Standard       17x13, shaded
Tall           19x14, shaded
Standard flat  17x13, no shading
```

This permits immediate in-game comparison while keeping each result
identifiable in notes. A future slider may be added only for a deliberately
generated finite range and must visibly snap to the actual packaged variants.

## Build-time variant generator

Create a local generator rather than hand-copying font files and metadata.
It accepts a small manifest such as:

```toml
[[font]]
id = "ibm_plex"
source = ".../ibm-plex-sans-condensed.ttf"
license = "OFL-1.1"

[[font.variant]]
id = "tall_shaded"
size = 19
line_height = 14
allow_shading = true
```

For every declared variant it must:

1. copy the unchanged source TTF/OTF to a unique asset filename;
2. create a unique `.meta.toml` asset ID with the requested metadata;
3. emit the Font Lab registry data consumed by GML;
4. include the source license text;
5. validate that all declared assets, metadata IDs, and registry names match;
6. run the Unicode coverage audit for each language contract associated with
   the font.

The generator does not alter outlines, cmap entries, advance widths, or other
font internals.

## Test protocol

For each font and language:

1. Confirm glyph coverage first; record missing code points and do not expose
   the candidate for that language.
2. Test one baseline variant.
3. Compare the same size with shading toggled.
4. Compare one neighbouring size/line-height variant.
5. Check Settings, a narrow button, dialogue textbox, long tooltip or popup,
   Journal, and a title-screen restart.
6. Record: family, source/version/license, language, variant, role target,
   visible clipping, wrapping, readability, and verdict.
7. Promote only the winning combination to a named preset; retain failed
   variants only in local test history.

For Chinese, Japanese, and Korean, automated coverage is necessary but not
sufficient. They require a native-reader or trusted external visual review;
the Lab can still verify clipping, line height, fallback squares, and layout.

## Calibration record

### IBM Plex, Font Lab 0.0.19

In-game review confirmed that `19x14` is far too large in the current UI for
English, Bulgarian, and Russian. It is rejected as a general profile.

| Language | Good variants | Rejected variant | Notes |
|---|---|---|---|
| English | `14x12 shaded`, `17x13 shaded`, `17x13 flat` | `19x14 shaded` | Both 17x13 render modes are visually good. |
| Russian | `14x12 shaded`, `17x13 shaded`, `17x13 flat` | `19x14 shaded` | Both 17x13 render modes are visually good. |
| Bulgarian | `14x12 shaded` | `17x13 shaded`, `19x14 shaded` | 17x13 is already too large. |

Chinese, Korean, Japanese, and other languages remain unreviewed. Do not mark
them supported based on this matrix.

The difference between Bulgarian and English/Russian confirms that the Lab
must persist the result by language and must support assigning variants to text
roles separately.

## Implementation order

1. Refactor the current registry from `choice -> asset` to
   `family -> variants -> asset` without changing the normal chooser.
2. Add a separate persisted Lab selection per language.
3. Build the generator and use it for one family only: IBM Plex, with the
   existing 19x14 test and two adjacent controlled variants.
4. Add the Font Lab Settings category and apply/save behavior.
5. Test restart persistence and all three roles together.
6. Add one font family at a time, using the generator and test protocol.
7. Add per-role Lab selection only after the all-roles workflow is proven.
8. Extract a clean player release containing presets only; omit Lab variants,
   experimental fonts, and test UI.

## Acceptance boundary

The Lab is a real-engine calibration tool, not an automated quality judge.
It can make comparisons quick and repeatable, but it cannot decide subjective
readability or guarantee every script is linguistically correct. No candidate
is marked supported until glyph coverage, in-game rendering, and visual review
all pass.

## Calibration record — expanded batch (2026-09-04)

The selector is now stable enough for comparative testing: each text role has
its own selection, labels update without the former `extra_local_*` fallback,
and tall variants can be restricted to the roles where they fit.

### In-game visual observations

| Family | Current observation | Next action |
|---|---|---|
| Marmelad | Excellent; keep unchanged. | Candidate for a future preset. |
| Playpen Sans | Readable and visually appealing. | Keep for further language/role review. |
| Roboto, Play, IBM Plex | Good baseline choices. | Keep. |
| IBM Plex Compact | `14x12` and `17x13` are good; `19x14` is too large for UI. | Offer `19x14` only for popup descriptions and dialogue text. |
| Monomakh, Ponomar | Generally very good, with slight apparent clipping. | Compare 17x13 shaded/flat before deciding. |
| Triodion | Taller Ponomar-style candidate. | Test separately; do not assume it inherits Ponomar's result. |
| Cormorant Infant Italic | Attractive but too delicate at the current test metrics. | Investigate larger/shaded variants rather than promoting yet. |
| Handjet | Unconvincing at the current metrics. | Recalibrate before judging the family. |
| Sofia family | Condensed and Extra Condensed appear eaten/clipped. | Diagnose metrics/shading before release consideration. |

These are visual observations, not yet proof of a renderer cause. Small
families, ascenders/descenders, shading, glyph bearings, and chosen line height
can each contribute to the apparent clipping.

### Language coverage status

Real installed translation assets were used where available. Polish (`pol`) is
now included in the Lab. It adds `ĄąĆćĘęŁłŃńŚśŹźŻż`: every current candidate
passes except Ponomar and Triodion, which are therefore hidden for Polish.

Turkish must be audited against its actual translation asset once installed;
do not infer support merely from its normal Latin appearance. Indonesian cannot
currently share the Latin/Cyrillic candidates because its installed translation
contains CJK characters. Chinese, Japanese, and Korean require their own font
families plus native-reader visual review.

### Test policy for the next pass

Use `14 flat`, `17 shaded`, and `17 flat` for UI comparisons. The `19 tall`
variant is deliberately unavailable for All text and Standard UI, and appears
only under Popup descriptions and Dialogue text. This prevents an oversized
variant from accidentally becoming the global UI font while retaining it for
the roomy text boxes where it may be useful.

### Lab navigation revision (0.0.29)

The combined chooser became too long to make later families reachable in a
reasonable number of clicks. The normal All text chooser now contains only the
direct font choices. Test metrics use a separate **Test all-text variant**
button and a two-step picker: family first, variant second. The same family →
variant flow is used for each role override.

Handjet is rejected: every tested metric had visibly broken glyphs. Its files
and options were removed. `14x12` was also rejected and removed for Sofia
Condensed, Sofia Extra Condensed, and Cormorant Infant Italic. Sofia Condensed
at `17x13` is specifically retained for further testing because it renders
materially better than its compact variant.

### Language/variant gates after the next visual pass (0.0.30)

- **Cormorant Infant Italic:** rejected for all current languages; its 17x13
  rendering still clips glyphs. Remove the family and its assets.
- **Sofia Condensed / Sofia Extra Condensed:** reject for Latin-script
  languages; retain only for Bulgarian and Russian at 17x13+ because their
  Cyrillic rendering is visually strong.
- **IBM Plex / Polish:** allow only the two 17x13 variants. Compact 14x12 and
  Tall 19x14 are hidden for Polish.
- **IBM Plex / English, Bulgarian, Russian, Portuguese:** current tested
  variants are acceptable, with the existing role restriction for Tall.
- **Turkish:** out of scope for now because the supplied external language mod
  does not install correctly; do not change its files on behalf of its author.

### Test UI localisation boundary

The Lab's temporary settings labels currently use the `local.missing` hook and
language strings embedded in GML. This is acceptable during calibration: it
does not modify a translation package or write into another mod's assets. A
player-facing release must move these labels to ordinary external localization
assets, with the GML code retaining only stable localization keys.

### 0.0.31 regression fix

Version 0.0.30 emitted `languages` only for IBM variants with a special
restriction. A saved Bulgarian selection could therefore reach a generated
variant with no such field, while English happened to use a variant that had
one. The generator now emits a language list for every variant, and the Lab
uses that mandatory field for all filtering. This restores a single safe code
path for every supported language and for old saved selections.

### Expanded metric pass (0.0.32)

- **Monomakh:** visually interesting and usable in Cyrillic and Latin. Add
  17x13 shaded/flat plus 19x14 dialogue/popup comparisons.
- **Ponomar / Triodion:** the original direct 14x12 rendering is visibly
  compressed, especially in Russian; remove those direct choices and test
  only the larger Lab variants. German and Portuguese need the same pass.
- **Playpen Sans:** visually approved for both Cyrillic and Latin; expose it
  for Russian despite the audit's invisible U+202F spacing exception.
- **IBM Plex / Russian:** keep Compact for global/UI use, hide both 17x13
  variants, and retain Tall only for descriptions/dialogue experimentation.
- **Polish:** remains IBM Plex 17x13 only.

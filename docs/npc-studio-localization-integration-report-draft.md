# Draft email: community localization integration findings

**Suggested subject:** Community language packs — localization integration findings and requests

Hello NPC Studio team,

I am contributing to a work-in-progress community language pack for *Fields of
Mistria*. I am writing to share a small set of reproducible localization
integration findings from the 1.0.2 game assets and in-game testing. These
affect community-created languages generally, rather than one particular
translation.

The goal is not to replace official localization support or redistribute game
assets. Community packs can register a language through the existing
localization format and ship only their own localization overrides and small
compatibility files. I would appreciate confirmation that this approach is
acceptable, and would especially welcome official support for the cases below.

The Bulgarian pack below is one reproducible example; it is not the subject of
the requests:

`https://www.nexusmods.com/fieldsofmistria/mods/918`

## Summary of requests

1. Provide one complete, current, English localization source catalog (or an
   official export path) for each game version.
2. Expose runtime-only UI strings and relationship content through the normal
   localization source data.
3. Route the Player notebook's hardcoded `Lvl {}` label through localization.
4. Let language-specific UI sprites and loading-screen assets resolve through
   the registered language code rather than a hardcoded list of shipped
   languages.
5. Route the Cooking menu's baked level label through a generic
   language-aware asset lookup or normal localization data.
6. Document the supported workflow for community language packs, including
   language registration, source caches, fonts, and language-specific assets.

## Findings

### 1. No single shipped source cache is a complete translator reference

The 1.0.2 archive has one `translations/*.meta.toml` file and one
`source_caches/*.meta.toml` file per shipped language. However, the source
caches do not contain the same set of keys.

- The largest inspected cache, Simplified Chinese, has 43,282 keys.
- Other shipped caches range from 34,176 to 42,256 keys.
- Reconciling all official caches produced a 43,565-key catalog.
- 606 shared keys had different English source values between caches.

This means a community translator cannot use one official source-cache file as
a complete and current reference. Reconciling the shipped caches is possible,
but it introduces avoidable uncertainty and manual conflict review. An
official English source catalog would remove that burden for every language
pack.

### 2. Some player-visible strings are runtime data, not localization entries

The following player-facing UI strings were absent from the reconciled source
caches and had to be collected separately from runtime data or added manually:

```text
ui/character_customization/head_gear/4/name
ui/character_customization/top/3/name
ui/character_customization/feet/3/name

misc_local/select_your_birthday
misc_local/choose_a_vsync
misc_local/vsync_off
misc_local/vsync_on
misc_local/vsync_adaptive
misc_local/frame_rate_cap
misc_local/brightness
misc_local/saturation
```

The three customization labels are present in
`assets/fiddle/ui/character_customization.toml`. The settings labels are
player-visible at runtime but are not present in the normal source-cache
catalog. Please consider adding all of these strings to the canonical
localization source data.

### 3. Breakup letters and follow-up conversations are not in the normal source catalog

The game contains player-visible breakup content that is absent from the
English source-key inventory used by normal localization extraction:

- `assets/fiddle/letters.toml` contains 12 `*_break_up` letters, one per
  romanceable NPC.
- `assets/t2/Conversations/General Dialogue/break_up.c.toml` contains the
  associated follow-up conversations.
- Korean and both Chinese packs contain 176 breakup follow-up conversation
  keys; French, Japanese, Russian, and Spanish do not contain that block.

Could these letters and conversations be included in the standard source cache
or an official supplemental localization export? Without that, a community
translation can easily miss real late-game content.

### 4. The Player notebook level label bypasses the localization key

The game already has a localization key:

```toml
"misc_local/renown_lvl_insert" = "..."
```

But the Player/Info notebook panel displays the level through a hardcoded
string in `assets/gml/scripts/UI/Anchor/Menus/PlayerMenu.gml`:

```gml
format("Lvl {}", renown_to_level(ARI.renown))
```

As a result, the notebook still displays `Lvl 0` even when the active language
provides a translation for `misc_local/renown_lvl_insert`.

A community pack can currently use a small `ui.menu_opened` compatibility hook
to replace that displayed text after the menu opens. This works in-game, but
an official fix would be safer: use the existing localization key when the
label is constructed, or expose the label as normal localizable UI data.

### 5. Some localized UI sprite paths are hardcoded to Russian

`PlayerMenu.gml` selects the journal inventory section tabs with:

```gml
var insert = local_language() == "rus" ? "_ru" : "";
```

This controls these assets:

```text
spr_ui_journal_inventory_section_a
spr_ui_journal_inventory_section_b
spr_ui_journal_inventory_section_c
```

Adding `*_<language>` assets for a newly registered language alone cannot make
the game use them; the code only recognizes `rus`. A language-to-asset mapping
in the localization definition, or a generic resolver based on the active
language code, would let community languages provide their own tabs without
replacing engine UI code.

### 6. Loading-screen language assets do not resolve generically

A language pack can register a new language in `l10n.meta.toml`, but a
loading-screen asset named with that new language suffix was not selected by
the game. In particular, registering a separate `_bg` asset in a second atlas
did not make the game use it. Setting `atlas = "UI_1"` also produced a new
`UI_1Atlas_0` rather than adding the asset to the existing `UIAtlas`.

The working compatibility approach is to replace the vanilla English
loading-screen asset in the main `UI` atlas. The Bulgarian package uses the
English asset ID as `replace_id` and keeps `atlas = "UI"`:

```toml
[meta_properties]
replace_id = "95e06b7226a0b1cc"
asset_kind = "Animation"

[asset_properties]
frame_size = [262, 126]
atlas = "UI"
tags = ["manual-load"]
```

This works in-game, but it replaces the English loading screen rather than
adding an independently selectable `_bg` asset. It is therefore a practical
single-language-mod workaround, not a generic language-aware asset path.

Could you expose a generic language-aware loading-screen resolver, or document
the supported naming/metadata path for loading-screen assets in community
language packs? If the intended solution is to place new language assets in
the main atlas, the required atlas metadata and language-selection rule would
also be useful to document.

### 7. The Cooking menu's baked `Lvl` label has no language-aware asset path

The cooking recipe UI does not use the small kitchen-level tooltip icon for
its requirement label. The furnace icon and baked `Lvl` text are both part of
one full-size asset:

```text
assets/animations/UI NEW/Crafting/Cooking/spr_ui_cooking_backplate.png
```

The asset is a 410×234 UI animation. A community language can make a complete
localized copy, but the normal Cooking UI definition continues to resolve the
un-suffixed `spr_ui_cooking_backplate` asset. It does not select a
language-specific variant automatically.

A community pack currently needs a `ui.menu_opened` hook. The hook must defer
until `CraftingMenu.initialize()` has populated the menu's context, then, only
for `RecipeContext.Cooking`, replace `menu.book` with the localized backplate
sprite. Applying the replacement directly in `ui.menu_opened` is too early
and is overwritten by initialization.

This works in-game, but it requires both a full replacement image and a timing-
sensitive GML hook for a small piece of localizable UI. A generic
language-aware backplate resolver, a post-initialize hook, or separating the
level label from the baked image would let community language packs support it
without this workaround.

## What already works well

- A new language can be registered through `assets/localization/l10n.meta.toml`
  with matching translation and source-cache assets.
- Conditional localization tags such as `<he>`, `<she>`, and `<they>` work in
  player-visible text, including quest descriptions.
- Existing font mappings can be configured by language and text style through
  `fiddle/ui/text_styles.toml`. This lets each language pack choose a suitable
  built-in font; for example, `fnt_silver` includes `Ѝ`, `ѝ`, and Bulgarian
  quotation marks.

## Reproduction material available

I can provide the following on request without sharing the original game
archive or extracted copyrighted assets:

- the reconciliation report containing cache key counts and conflict IDs;
- the exact list of runtime-only localization keys;
- minimal community language-pack examples that demonstrate the notebook
  `Lvl {}` issue and the Cooking-menu behavior;
- screenshots / a minimal reproduction for the loading-screen and journal-tab
  behavior;
- representative language-pack source and compatibility hooks.

Thank you for your time, and thank you for making community localization
possible. An official source catalog and a few generic language-asset hooks
would make it much easier for translators to provide complete, maintainable
localizations without engine workarounds.

Best,

AcTePuKc

---

## Internal notes - do not send as part of the email

- This report is based on the inspected 1.0.2 archive. Before sending, check
  the currently installed game version; if it is newer, rerun the extraction
  pipeline and update the counts / remove items the developers have already
  fixed.
- Do not include the Discord history, AI discussion, contributor disputes, or
  claims about priority. The technical evidence is enough.
- The font section is intentionally described as a working route, not a bug.
- Keep the report's wording conditional where only in-game behavior was
  observed (especially loading screens), rather than claiming a code path that
  has not yet been traced.
- The Cooking-backplate workaround was confirmed in-game on 2026-08-12 using
  a test package staged from the current root `bul.meta.toml`, not the legacy
  `package/` snapshot. Keep that distinction when preparing a future release.

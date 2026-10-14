# Font POC findings — 2026-09

## Scope

This note records the local font experiments for the Bulgarian localization.
The goal is to distinguish font selection, font contents, font metrics, asset
metadata, and the unrelated sprite-font system.

## Confirmed runtime path

The game loads `fiddle/ui/text_styles.toml` through `load_text_styles()` in
`gml/scripts/GameplaySystems/FiddleParsers.gml`. For each text style and each
language, the loader selects the language-specific font and falls back to the
`standard` entry for that style when necessary.

The selected font is then assigned to text nodes by the UI anchor code. This
is the path used by the language menu, dialogue, popup descriptions, and other
ordinary text surfaces.

`fiddle/fonts/sprite_fonts.toml` is a separate bitmap-font registry. It is used
for UI numbers and fixed sprite-font elements such as damage values, levels,
prices, and calendar values. It does not select or resize the ordinary TTF
used for dialogue.

`fiddle/fonts/text_widths.toml` explicitly says that it is not used in the
game. It is a reference table for external width calculations. Adding a
character or changing a width there cannot add a glyph or resize a runtime
TTF. A repository-wide search of the extracted GML also found no runtime
reader for `text_widths`; the only width calls use GameMaker's active font
(`string_width`, `string_width_font`, and `string_height`).

## Control experiments

### Exact Silver copy under a new asset name

The official game `fnt_silver.ttf` was copied byte-for-byte and packaged as
`fonts/fnt_mistria_birdseed_bul.ttf`, with a separate Bulgarian asset ID and
all three Bulgarian `text_styles.toml` mappings pointing to it.

The first attempt used an old 0.0.11 package and is invalid as a runtime
control. The corrected current-package control is stored locally under:

```text
C:\WebStuff\FieldsOfMistria_Mod\_private_work\font-control-test-current-20260901\Bulgarian Localization 0.1.5-font-control-silver-copy.zip
```

### Zpix sentinel

The same current package and the same custom asset registration were used, but
the TTF payload was replaced with the official `fnt_zpix.ttf`.

The result visibly changed only the Bulgarian interface and dialogue. The
Bulgarian text became larger and adopted the Zpix appearance, while the other
languages retained their own fonts. `Ѝ` and `ѝ` were absent, exactly as predicted
by the Zpix cmap, while Bulgarian quotation marks were present.

This proves that the custom TTF asset is loaded and selected by the game. There
is no hidden requirement in `sprite_fonts.toml` for this path.

## Glyph and size conclusions

The five required Bulgarian characters are `Ѝ`, `ѝ`, `„`, `“`, and `”`.
Both Silver and Zpix contain the quotation marks, so both can display them.
Only Silver among the shipped compatible candidates contains all five.

The external candidates were much larger because their TTF metrics and glyph
geometry differ from the game's pixel fonts. The visible size is affected by
the TTF's em box, ascent/descent, cap height, glyph bounds, advance widths, and
the game's nominal rendering size. The control experiment with one identical
IBM Plex Sans TTF showed that `minimum_expected_size` and
`minimum_expected_line_height` do affect the rendered result in practice:
10x10 was too small and lost portions of strokes, while 19x14 was visibly too
large. These values are therefore meaningful runtime hints, although they are
not universal scale values and still require in-game verification.

The first three external candidates tested from the current package were:

```text
Comfortaa
Exo 2
IBM Plex Sans Condensed
```

All three contained the five required characters. Comfortaa looked rounded and
italic-like; Exo 2 was usable but large; IBM Plex Sans Condensed was the best
visual candidate in that early comparison, but it was later rejected for
Bulgarian because practical reduced sizes clipped parts of its Cyrillic glyphs.

The IBM Plex Sans size control produced these practical observations:

```text
10x10  — too small; visible strokes were lost
19x14  — too large
15x13  — readable, but caused undesirable line wrapping
14x12  — best balance so far, but still slightly too large
13x12  — rejected; it cuts parts of the letters again
```

The 10x10 and 19x14 results used the same TTF and confirmed that the metadata
values affect rendering. The intermediate 14x12 and 15x13 tests used
`allow_shading = true`; this is the appropriate direction for an external
vector font and avoids treating it like the game's pixel fonts.

### Multi-language add-on calibration

The first Font Choices package accidentally assigned the external fonts a
single `16x13` / `allow_shading = false` profile. That was too large for main
menu buttons and did not match the successful IBM Plex experiment. The next
calibration package uses `14x12` / `allow_shading = true` for IBM Plex, Play,
and Roboto Condensed. It must be evaluated in the main menu as well as ordinary
dialogue and settings UI before any candidate is retained.

### Persistence bug and fix

`font_choices_act.json` correctly stored the selected profile for each language.
The reset came from initialization order: the config could be cached before
`TEXT_STYLES` existed, causing the first application attempt to do nothing.

`mmapi_register` is a recurring tick callback, not a one-shot startup callback.
The correct implementation waits in that tick until `TEXT_STYLES` exists, then
applies the stored assets once *without* `ANCHOR.language_refresh()`. Calling
that refresh continuously rebuilt localization nodes and produced placeholder
text. `ANCHOR.language_refresh()` is reserved for the player's live font switch.

The current game build additionally emits `game.title_entered` only after its
Setup code has loaded `TEXT_STYLES`, created Anchor, spawned the title menu, and
started that menu. Font Choices uses this event as the reliable post-Setup point
to apply the stored profile and refresh the active language once.

Startup must validate the **active** language's asset specifically. Applying
all profiles together and treating any successful one as success is incorrect:
an already-present built-in font for another language can mask the fact that the
selected custom asset is not registered yet. The startup tick therefore retries
only the active language until that exact asset has applied.

## Decisive startup-persistence result

The installed game's final merged `assets/fiddle/ui/text_styles.toml` was read
directly after the Font Choices persistence tests. It contains:

```toml
[standard]
bul = "fnt_silver"

[popup_description]
bul = "fnt_silver"

[textbox]
bul = "fnt_silver"
```

This is the table that Setup reads into `TEXT_STYLES` on every boot. The
Font Choices config correctly retained `selected.bul = "play"`, but a config
file cannot alter this merged asset table before Setup consumes it. Runtime
switching is useful for a live preview inside an already running game; it is
not a reliable title-screen persistence mechanism.

Therefore, persistent title-screen font selection requires a static package
whose `fiddle/ui/text_styles.toml` maps each target language to its intended
font. The practical distribution choices are curated, mutually exclusive font
profile packages (for example, Silver default, Play profile, or Roboto profile)
or an external pre-launch profile generator. A pure in-game CFG selector cannot
provide that behavior safely with the current load order.

## TOML composition: language and font profiles can coexist

MOMI's generic TOML installer recursively merges tables into the installed
destination file. A font profile therefore does **not** need to replace the
complete `fiddle/ui/text_styles.toml`. It can patch only one language and only
the intended text roles, for example:

```toml
[standard]
bul = "fnt_font_choices_play"

[popup_description]
bul = "fnt_silver"

[textbox]
bul = "fnt_silver"
```

This leaves all non-Bulgarian mappings, and unrelated entries from the
Bulgarian localization, intact. It enables static startup-safe profiles such
as:

- one font for all three roles;
- compact font for `standard`, clearer font for `textbox` and descriptions;
- a profile that changes Bulgarian only, with a separate profile for another
  language.

Two selected packages that assign the *same role and language key* still have
an intentional conflict: the later installed patch wins. The distribution
should therefore make every profile's target language and roles explicit and
ask the player to choose one profile per target language.

## Available candidates

The local inventory found these compact candidates containing all five required
characters:

```text
Comfortaa
Exo 2
IBM Plex Sans Condensed
Noto Sans Condensed
Play
Press Start 2P
Source Sans 3
Tiny5
Sofia Sans variants
```

These are candidates for isolated tests only. They must not be added to the
release package until the size, line wrapping, punctuation, shading, and all
three text styles have been verified in-game.

## Correct model for a future font mod

For an unmodified official font copied from the SDK or another permitted
source, the package must provide:

```text
fonts/<asset-name>.ttf
fonts/<asset-name>.meta.toml
fiddle/ui/text_styles.toml
```

The TTF filename/asset name and the `text_styles.toml` reference must match.
The font metadata must use sensible size and line-height expectations. The
actual glyphs and their advance widths remain inside the TTF.

No entry should be added to `sprite_fonts.toml` for ordinary dialogue text.
`text_widths.toml` may be updated later for external QA, but that is not a
runtime fix.

## Next experiment

The current practical choice is therefore the 14x12 range, with a possible
one-pixel adjustment only if a later controlled test improves wrapping without
cutting glyphs. The 13x12 test was rejected because it cuts parts of letters.

## `text_widths.toml` control result

The `0.1.16-text-widths-only-control` package added deliberately absurd width
values for `Ѝѝ„“”` while leaving the TTF, font metadata, and `text_styles.toml`
unchanged. This was a clean runtime control for the theory that
`text_widths.toml` might affect rendering. The package was valid and isolated
for in-game comparison. The result confirmed that this file is not the source
of the displayed glyph size or shape.

## Shading/edge observation

The Russian and Bulgarian screens are not using the same font. In the vanilla
`fiddle/ui/text_styles.toml`, `rus` resolves to `fnt_mistria_birdseed` for the
standard style and inherits that same font for the other styles. The Bulgarian
package currently resolves `bul` to `fnt_silver` for `standard`,
`popup_description`, and `textbox`.

Both official font metadata files currently say `allow_shading = false`. This
means the darker edge seen in the Russian UI is not evidence that Russian has
that flag enabled. It is more likely a visual property of Birdseed itself,
its rasterization, or the common text LUT/shader applied by the UI. The GML
sets the active TTF with `draw_set_font(node.font)` and separately applies LUT
data; it does not select a language-specific shadow option here.

Therefore the next meaningful comparison is a same-font comparison (for
example, Bulgarian mapped to Birdseed), not an arbitrary `allow_shading = true`
test. Changing that flag should remain a separate experiment only after the
actual Russian/Birdseed rendering path is reproduced.

The Birdseed comparison package was tested in-game. It produced the compact,
readable text seen in the Russian-style UI, but it did not produce an
additional shadow when `allow_shading = false`. This confirms that the visible
Russian edge is not controlled by that metadata flag alone; it belongs to the
font/rasterization/rendering combination.

## Player-facing font choice

The current localization format has one Bulgarian mapping per text style, so
it cannot expose two fonts as an in-game setting without adding new GML/UI
logic. The practical distribution model is two mutually exclusive packages:

```text
Bulgarian Localization — Birdseed Compact
Bulgarian Localization — Silver Clear
```

Each package keeps the same localization and changes only the Bulgarian font
asset and its `text_styles.toml` mapping. The player installs one. Installing
both should be documented as unsupported because the final asset resolution
would depend on package load order. This keeps the main translation package
simple and lets the player choose compact text or the larger, clearer font.

## Possible in-game selection through Mod Configs

The locally available `Mod Configs` mod supports editable string settings and
stores them through `mmapi_config_read_valid`/`mmapi_config_write`. Its UI
explicitly marks root settings as applying on the next launch. This makes a
font selector technically feasible without live font swapping:

```text
font_style = "birdseed"  # or "silver"
```

The Bulgarian package could include both TTF assets, read and validate this
setting during its startup registration, and select the matching Bulgarian
font before the game's `TEXT_STYLES = load_text_styles()` call. This needs a
small isolated GML control test to confirm startup ordering and should not be
merged into the translation package until verified. If that ordering is not
reliably available, the fallback remains two separate font packages.

## Why the old Birdseed POC could show blank characters

The old work contains two separate mechanisms that were accidentally mixed:

1. adding Unicode mappings and outlines to the Birdseed TTF; and
2. editing `spr_ui_dialogue_font_birdseed_bof`, an 11x14 baked animation atlas.

The ordinary UI/text path selects the TTF through `text_styles.toml`; the
dialogue atlas is a separate baked asset and is not a glyph registry for the
ordinary TTF. The old atlas experiment appended five frames and another
experiment copied them into existing slots (`136`, `174`, `175`, `176`, `177`).
That slot-reuse approach could make the displayed bitmap unrelated to the
Unicode glyph selected by the TTF, so it is a credible source of blank or
wrong-looking characters. It should not be part of a normal custom-TTF test.

The old custom TTF itself did contain mappings and non-empty outlines for all
five characters. However, its first metric version had unsafe values: both
accented-I glyphs were given an advance width of `647` instead of the native
Birdseed widths (`896` for `И`, `768` for `и`), and `Ѝ` reached y=1293 while the
original font's upper extent was about y=1280. The quotation marks also had
non-zero left bearings and unusual vertical bounds. These values could cause
clipping, bad placement, or a renderer-specific blank result even though the
cmap entry existed.

The reliable diagnosis is therefore: the characters were not missing from the
source data; the old POC was not a clean single-variable test. It combined a
derived TTF with unsafe glyph metrics and, in a separate branch, atlas slot
rewriting. Future tests must use the current package, a single TTF selected by
`text_styles.toml`, and validated cmap, outline, advance, and bounding-box
metrics. No `sprite_fonts.toml` or `text_widths.toml` entry can repair this
runtime path.

`text_widths.toml` can still be useful as a *template* for an external QA or
font-generation tool, because it lists representative pixel widths. It is not
the source from which the game generates glyphs, and adding Bulgarian entries
there would not change the in-game renderer.

Only if no metadata combination produces an acceptable result should we
consider TTF metric normalization. That would preserve the official outlines
while adjusting the font's em/vertical metrics and advance widths, and would
create a derived font asset that must remain separate from the normal release
package.

## Runtime selector proof — 2026-09-02

The font selector has now been tested in a disposable package and works in a
loaded save. The decisive correction was to modify the live `TEXT_STYLES`
object, not the source value returned by `fiddle_get("ui/text_styles")`.

Vanilla code establishes the relevant sequence:

```gml
TEXT_STYLES = load_text_styles();
```

`load_text_styles()` converts the text asset names from TOML with
`string_to_asset`, so the values stored in `TEXT_STYLES` are asset IDs (i64),
not strings. A runtime selector must therefore use `try_string_to_asset()` or
`string_to_asset()` before assigning a font. Assigning `"fnt_silver"` directly
caused the expected crash: `type error, expected i64, found string`.

After changing the Bulgarian values in `TEXT_STYLES.standard`,
`TEXT_STYLES.popup_description`, and `TEXT_STYLES.textbox`, the selector calls:

```gml
ANCHOR.language_refresh();
```

This refreshes existing non-forced Anchor text nodes immediately. The
Birdseed/Silver difference was visible in-game without restarting.

The selector can inject a page in Settings at the title screen through
`ui.menu_opened` and `Menu.Settings`. Config-file IO (`mmapi_config_write`) is
not ready until the game has initialized a save; title-screen selections can
still be applied in memory and queued for persistence after entering a save.

For custom Settings labels, `local.missing` must be declared in
`manifest.toml`, and its callback signature is `(value, context)`, not just
`(context)`. The latter mistake produced literal `MISSING` labels despite the
page itself loading correctly.

### Add-on packaging direction

This mechanism supports a separate **Bulgarian Fonts** add-on: the localization
package remains responsible for language data, while the add-on ships optional
TTF assets, their metadata, and the Settings selector. It should not ship a
competing `fiddle/ui/text_styles.toml`; the selector applies the active font to
the live `TEXT_STYLES` mapping. The add-on requires Bulgarian Localization to
be installed and Bulgarian to be the selected game language, but it does not
need to duplicate the translations.

## Candidate research and test order — 2026-09-02

The add-on should be a small independent package, for example **Bulgarian Font
Choices**. It contains the GML selector, font assets, font metadata, and its
own Settings category. It must not contain localization strings or a
replacement `text_styles.toml`; those belong to the localization package and
would create a load-order conflict. The selector changes only the three live
Bulgarian entries in `TEXT_STYLES` and calls `ANCHOR.language_refresh()`.

The selector has a working two-choice proof of concept:

```text
Birdseed — compact pixel-style option
Silver   — the game's existing clear option
```

The player-facing UI should be one button, `Избери шрифт…`, which opens a
two-or-more-option popup. A title-screen choice can be applied immediately in
memory and saved after a world is initialized.

### Candidate priorities

**IBM Plex Sans Condensed is not a release candidate.** It looked attractive
at larger sizes, but the local size experiments showed that reducing it toward
the space available in Fields of Mistria removes visible parts of glyphs. The
historical test archives include 16x13 and 19x14 variants; the lower-size
experiments are rejected for clipping. It remains useful only as a record of
what not to choose for this renderer.

1. **Roboto Condensed** — strong next candidate because its published font
   metadata includes both `cyrillic` and `cyrillic-ext` subsets, which covers
   Bulgarian `Ѝ`/`ѝ`; it is explicitly designed as a compact UI sans. It needs
   a local glyph and in-game size test before inclusion.
2. **Play** — already available locally and includes `cyrillic-ext`; its
   geometric appearance may fit the game better than a generic system UI font.
3. **Fira Sans Condensed** — a readable compact fallback worth testing after
   glyph validation; its narrower proportions are useful for game text that
   cannot be manually wrapped.
4. **Pixelify Sans, Tiny5, and Press Start 2P** — optional pixel-style
   experiments. They are stylistic alternatives rather than the default path:
   pixel fonts can become harsh or lose detail at the sizes this game uses.

### Acceptance checks for every candidate

* Verify the exact five required characters: `Ѝ`, `ѝ`, `„`, `“`, `”`.
* Test the Settings page, dialogue, choice buttons, long item descriptions,
  journal text, and a narrow UI element that cannot be manually reflowed.
* Test at least two metadata sizes around the first usable result; reject
  clipping even if the nominal size looks smaller.
* Confirm the font changes live through `TEXT_STYLES` and remains selected
  after entering a save and restarting the game.
* Keep the font's OFL/license text in the add-on package or release sources.

IBM documents Plex as an open-source family intended for UI use and with
Cyrillic support. Google Fonts metadata lists `cyrillic-ext` for Roboto
Condensed and Play. Those source claims are screening signals only; the local
glyph check and in-game test remain the release gate.

### General-purpose mod model

The add-on should be designed as **Font Choices**, not as a Bulgarian-only
font pack. Its internal data is a list of language profiles:

```text
profile(language = "bul")
  Birdseed
  Silver
  <future tested Bulgarian fonts>

profile(language = "eng")
  <future English-compatible fonts>

profile(language = "rus")
  <future Cyrillic-compatible fonts>
```

The same selector code can apply any profile by assigning its checked font
asset ID to `TEXT_STYLES.standard`, `TEXT_STYLES.popup_description`, and
`TEXT_STYLES.textbox` for that language, then calling
`ANCHOR.language_refresh()`. The UI should show only profiles whose language
is installed and whose font asset resolves successfully. This keeps the mod
useful for Latin, Cyrillic, or other language packs without claiming that one
font is suitable for every script.

The first build should expose only the proven Bulgarian profile (Birdseed and
Silver). The code should nevertheless use the profile model from day one, so a
future contributor can add a language and a checked font entry without
rewriting the menu or runtime logic.

## Confirmed boot-time persistence — Font Choices 0.0.13

This supersedes the earlier conclusion that a pure in-game selector could not
persist to the title screen. That conclusion was correct for **MMAPI
`mod_data` config files**, but it did not account for the game's own settings
store.

The vanilla settings loader runs before language selection, `TEXT_STYLES`, and
`TitleMenu`:

```gml
var settings = get_default_settings();
data = try_read_json_file(SETTINGS_PATH);
settings = MapWrap(patch_object(data.settings, settings));
...
local_set_language(SETTINGS.get("language"));
...
TEXT_STYLES = load_text_styles();
```

`patch_object(patch_obj, target_obj)` copies every defined key from the saved
JSON object; it does not restrict the object to the game's default setting
names. `MapWrap.set(key, value)` likewise accepts an arbitrary key, and
`save_settings()` writes its complete inner object back to `settings.json`.

Font Choices therefore stores its per-language selection in one private game
setting:

```text
font_choices_selected = {
  bul: "play",
  eng: "play",
  rus: "birdseed"
}
```

At `game.title_entered` the mod reads that already-loaded value, resolves the
font name with `try_string_to_asset()`, assigns asset IDs to the active
language's `standard`, `popup_description`, and `textbox` entries in the live
`TEXT_STYLES`, and calls `ANCHOR.language_refresh()` exactly once.

This was tested successfully: a selected font survived a complete game exit
and was visibly applied on the next title screen, before opening a save. The
selector remains an independent universal mod: it neither ships translations
nor replaces a localization package's `text_styles.toml`.

### Rejected startup approaches

- `mmapi_config_*` / `mod_data`: valid after a loaded world but unavailable at
  title, so it cannot be the sole persistence source for a title-screen choice.
- Wrapping `TitleMenu.on_think()`: unsafe. The experiment interfered with mouse
  and keyboard handling and did not reach a safe MMAPI I/O state. Do not use it.
- Assigning a font name string directly to `TEXT_STYLES`: invalid; its values
  must be resolved asset IDs (i64).

### Next controlled experiments

1. **Text-role profiles first.** Keep the known working fonts and test only
   one variable at a time: `standard` alone, then `popup_description` and
   `textbox`. A mixed profile such as compact Play for ordinary UI and clearer
   Silver for dialogue can solve cramped buttons without changing the Journal
   layout globally.
2. **IBM Plex re-calibration second.** Treat it as an English-only candidate.
   Test its metadata sizes independently; do not reintroduce it for Bulgarian,
   where reduced Cyrillic glyphs clipped.
3. **One new candidate at a time.** After role behavior is understood, add a
   single font/language candidate and test title buttons, Settings, dialogue,
   popups, Journal, collections, and narrow labels before retaining it.

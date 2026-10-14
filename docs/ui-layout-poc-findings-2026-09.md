# UI layout POC findings — September 2026

## Confirmed capability: explicit Anchor element sizing

The game's Anchor UI nodes support:

```gml
node.set_size(width, height);
```

This is confirmed by vanilla UI code and by mod code that resizes UI elements.
It means the visual frame and hitbox of an existing Anchor node can be enlarged
without creating a replacement sprite asset.

## Scope matters

There are two distinct safe uses.

### 1. Controls created by our mod

These are the easy case. The object returned by `menu.button(...)` is part of
the game UI but was created by our code, so we can retain it and explicitly set
its width before/while adding the text label. Font Choices is the first safe
test bed for this.

Goal: let a choice button accommodate labels such as `Roboto Condensed (test)`
without truncation.

### 2. A specific vanilla control in a specific menu

This is possible only after examining that menu's runtime tree. The pattern is:

1. Hook the menu that contains the control.
2. Identify its exact Anchor element using stable context, text, or structure.
3. Measure the localized text (`string_width` / node dimensions as appropriate).
4. Resize the element and, if necessary, its parent row/panel.
5. Verify every affected language and controller/mouse navigation.

This must be narrow and per-menu. A global rule such as “make every button as
wide as its text” would cause collisions, clipped panels, broken scrolling, and
unpredictable layouts.

## Practical policy for the Bulgarian localization

- Keep translations naturally written first; do not shorten text merely because
  of a button until the screen has been inspected.
- Use a localized UI fix only where it materially improves readability.
- Prefer widening inside an existing panel if space exists.
- If the panel cannot grow safely, use a concise translation, a line break only
  where the game supports it, or leave that individual control unchanged.
- Record each targeted fix with the menu, the original dimensions, the new
  dimensions, and screenshots in Bulgarian and English.

## Next experiment

In Font Choices, change only its self-created selector button to a wider fixed
size. Confirm that the game keeps its frame, alignment, click target, keyboard
navigation, and popup behavior. That gives us a low-risk reference pattern
before touching any vanilla menu.

## First Font Choices sizing result

The `190x34` test was too large. Settings renders a separate label and button
control, so the test enlarged the control to nearly the full panel width while
also leaving a repeated label above it. The next test uses a compact label
(`Шрифт` / `Font`) and a `130x21` control with a short action label
(`Избери...` / `Choose...`).

The scalable buttons in interaction popups demonstrate a different, successful
game UI component. They are useful evidence that horizontally scalable button
frames exist, but they cannot be assumed to share the Settings control's layout
rules.

## Journal investigation boundary

The Journal is a multi-panel menu with page bounds, tabs, a scroller, and
controller navigation. Do not resize its outer book solely to fit text. First
inspect its menu tree and determine whether a safe per-language change can be
limited to a content panel or text width. A larger outer book is a separate POC.

## Wider Journal POC result — 2026-09-02

The larger outer Journal is technically possible. The working test package is
an isolated `Journal Wider POC`; it changes no localization, font, or unrelated
menu.

### Lifecycle discovery

The first hook ran and logged successfully but appeared to do nothing. The
reason is the vanilla Journal flow:

```gml
function set_active_sub_menu(menu) {
    self.reset(); // ANCHOR.free_children(self.canvas); self.initialize();
    self.sub_menu = ANCHOR.spawn_menu(menu);
}
```

`ui.menu_opened` for `Menu.Journal` is therefore too early: selecting its
initial tab immediately frees the modified book, pages, and diagnostic nodes.
The correct POC hook observes the child-menu open (Inventory, Relationships,
Collections, Settings, etc.), obtains the live `ANCHOR.get_menu(Menu.Journal)`,
and patches the newly rebuilt `journal.book` once per book instance.

### Confirmed visual result

The `+50 px per page` experiment produced a visibly wider Journal (+100 px
overall) in Inventory, Relationships, and Settings. It did not change height,
and the UI remained usable during the observed tab switching and normal input.

This proves all of the following:

- `Menu.Journal` is the correct root for the main book with right-side tabs.
- Its book, pages, headers, and body bounds can be changed after rebuild.
- A future user-facing setting such as `Normal / Wide Journal` is technically
  feasible and can be stored in the same boot-time game settings model used by
  Font Choices.

### What the POC does *not* solve

The test deliberately stretches the fixed 410x234 book art and fixed 189px
page art horizontally. That is useful proof, but it is not release quality:

- pixel-art borders and the central spine are stretched rather than extended;
- many page-specific child controls retain their original x positions, leaving
  unused space instead of automatically reflowing into the new width;
- individual pages (Inventory, Relationships, Settings, Collections, and
  others) each need their own width/reflow audit;
- the test intentionally does not add vertical room.

### Page audit: Inventory — first pass

Inventory is the first page checked against the wide-book POC. It is a useful
control because it combines fixed inventory slots, two columns, headers, and
textual information.

It mostly adapts without page-specific code:

- its information/equipment/skills sections derive their width from
  `journal.left_body.get_width()`;
- its inventory grid is built with `Align.Center` in `journal.right_page`;
- its bottom action section derives width from the resized inventory section.

The wide screenshot confirmed that these pieces remain coherent. Therefore no
manual Inventory offset should be added merely for consistency. This is the
first category of page result: **auto-adaptive**. Page-specific work is reserved
for screens that visibly retain fixed coordinates or fail to use the new space.

The next implementation phase is therefore **not** more arbitrary scaling.
It is a clean wide-book frame (composed or properly extendable pixel art), then
a small audit of each page's content root to decide which panels should gain
width and which should retain their vanilla layout. This can remain a separate
optional layout mod and must not be coupled to Bulgarian localization.

### Responsive size model

The game has two relevant coordinate spaces:

- `ANCHOR.screen_canvas` follows the live camera/view size (`CAMERA.view_width`
  and `CAMERA.view_height`);
- the Journal creates its own centred canvas with
  `set_size_to_minspec()`, i.e. `NORMAL_MINSPEC_WIDTH ×
  NORMAL_MINSPEC_HEIGHT` logical UI units.

The Layout mod must not use desktop-pixel rules such as “add 50 pixels at
1920×1080”. It should measure the Journal canvas's logical width and height,
reserve safe margins for the close glyph/HUD/toolbar, and choose a bounded
layout inside that rectangle. Display scaling then maps that logical layout to
the real monitor automatically.

A useful player-facing model is:

```text
Journal layout
  Auto    — widest/tallest clean layout that fits the current logical field
  Normal  — vanilla geometry
  Wide    — extra horizontal content room
  Tall    — extra vertical content room
  Large   — both, only when the field has enough room
```

The setting belongs in a separate universal layout mod. It can use a private
key in the game's `settings.json` (the proven Font Choices model), for example
`layout_choices.journal_mode`, and later expose the same choice through a
Settings page. The first version should keep the mode in the config/settings
store; it should not expose modes until their backplate art and page-specific
reflow have passed QA.

### Relationships page checkpoint — paused 2026-09-02

Work on the Relationships/`Жители` page is deliberately paused here while the
Bulgarian translation receives a small wording pass. Several of the remaining
bad wraps are caused by individual job-title translations, so they must be
corrected and re-tested before adding more universal layout complexity.

Current test source:

```text
C:\WebStuff\FieldsOfMistria_Mod\_private_work\journal-wider-poc-20260902
```

Current test package:

```text
C:\WebStuff\FieldsOfMistria_Mod\_private_work\Journal Wider POC 0.0.15 eight-column-gifts.zip
```

#### Confirmed working pieces

- The Journal is still `+50` logical pixels per page; this is the only outer
  size change.
- The Relationship details block is inset 14 logical pixels from the spine.
- Dateable NPCs keep their visible partner-status row. Non-dateable NPCs are
  detected through vanilla's disabled `relationship_field.icon` and do not
  reserve that row's vertical space.
- Text wrapping now uses `TextNode.lines()` (the actual post-reflow count), not
  a height/11 estimate. This stopped taller one-line fonts being misclassified
  as multi-line text.
- Version 0.0.15 uses the normal vanilla portrait and an 8-column gift grid:
  `Loved = 2 rows`, `Liked = 3 rows`. The grid no longer covers the portrait
  and frees one 17px logical gift row.

#### Rejected layout trials

- 10 columns plus the smaller portrait gave `Loved = 1 row` and `Liked = 2`,
  but visibly overlapped the photo and could leave the initial auto-selected
  profile portrait blank/stale. Do not revive this shape without a redesigned
  Relationship page.
- 9 columns still touched the portrait frame at the real Anchor scale.
- The earlier 7-column trial was structurally safe but left more unused width
  than necessary; 8 columns is the present balance.

#### Important next steps when work resumes

1. Apply and test the pending Bulgarian wording fixes first, especially the
   long job titles. Capture Reyna, Hemlock, Hayden, and one short-title NPC in
   each enabled font.
2. On 0.0.15, verify at least one known loved/liked gift's tooltip and normal
   NPC switching. The compact grid reuses vanilla slot construction and item
   ids, but this interaction check is still required.
3. Only if a corrected translation still collides, use the one freed gift row
   to spread the details block vertically. Do not add per-character offsets or
   special cases; measure rendered text and keep the solution font-independent.
4. The stretched book/page art remains POC-only. A release-quality universal
   mod still needs proper expandable pixel-art backplates and a per-page audit.

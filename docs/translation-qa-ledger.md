# Translation QA ledger

This is the working ledger for the Bulgarian localization. It records scope
and decisions; it is not a claim that a batch is final merely because it has a
translation or QA commit.

## QA continuation — 2026-10-23

The catalog is at **100% key coverage** (44,241/44,241 keys), but that is not
the same as 100% translated: after this pass, 43,853 values differ from English
and 388 still match (about 99.1% translated). Reviewing the fallback inventory
showed 384 are punctuation-only reactions or placeholder-only greetings; the
four unchanged text values are the proper name “Tsukihotaru” and the console
brands “Nintendo”, “PlayStation”, and “Xbox”. The comparison TSV and
`_reference/ukrainian/` are auxiliary reference material, not extra
live-package keys.

Reviewed and recorded the latest dialogue slice: Terithia's sunken-antiquities
line, Ryis's pond-skater terminology (standardized as “водомерка” in dialogue,
item name, and quest text), Adeline's crop-delivery response, Luc's moonlight
bee fact, and the Friday Night at the Inn drawing-club exchange. The mint pun
is set to “Колко освежаващо! Няма да те ментя, май сме един за друг!” These
are contextual text edits; they have not yet had an in-game layout check.

The fallback `infusions/sure_strike/description = "blank"` was an actual
English placeholder, not one of those punctuation-only entries; replaced it
with an ellipsis (the package normalizer converts a terminal em dash to an
ellipsis), consistent with the Ukrainian reference's dash indicating no
description. Treat this as a placeholder decision, not a meaning confirmed in
game. The generated package tables were rebuilt from the work shards and the
structural QA report is `.archive/qa-report-20261023-r3.json`: 0 missing,
extra, or empty entries; 0 placeholder mismatches; 0 unsupported pronoun tags;
and 0 Latin-letter warnings. The report also flags heuristic review queues
(205 style, 83 participle/gender, and 124 line-length candidates); these are
not confirmed errors. This is a successful structural check, not completion
of editorial QA. No ZIP was created in this continuation.

First scene-level pass under the new plan: Friday Night at the Inn, Group 2,
Cocktails `cocktails_2`. Read all eight lines in order against the English
source; used the official French column in the comparison table only as a
secondary clue. Corrected the drink's Bulgarian adjective agreement in lines
3–4 (“симпатично”, “зелено”, “свежо”) and smoothed “Oh, happy days” to “Ех,
хубави времена...”. Kept the player's approved mint/“ментя” wordplay in line
6. The full scene now passes the structural QA gate; it still needs an
in-game dialogue-box check. QA report: `.archive/qa-report-20261023-r4.json`.

Next scene-level pass: Drawing Club, Group 2, `drawing_2` (init plus lines
1–9). Read the complete ten-line exchange against English and checked the
official French column as a secondary reference. Changed “Хвана ме” to
“Позна” for “You got me”, made the shoulder/drawing instruction idiomatic,
smoothed March's hesitant “it's only natural”, and restored the exclamation in
Hayden's memento line. The farm question was initially mistaken for a line to
the player; the player clarified that March is looking at Hayden's sketchbook.
It now reads “Рисувал си и във фермата, Хейдън?”, keeping the fixed male
agreement because it refers to Hayden, not the player. The remaining lines
were kept; their meaning and speaker turns fit the scene. The full package
gate passes; visual fit is not yet checked in-game. Final QA report after the
clarification: `.archive/qa-report-20261023-r6.json`.

General QA reminder from the player: many festival, club, and group scenes are
NPC-to-NPC conversations that the player overhears. Resolve speaker and
addressee from the whole scene before interpreting second person, choosing
gender agreement, or adding `he/she/they` branches; some scenes do address Ari,
so this is a contextual check, not a blanket rule.

The presence of a player-choice `prompt` may help identify direct player
participation, but this remains a tentative heuristic: inspect its position
and branches in the dialogue flow. A prompt's absence does not establish that
Ari is only listening, and a prompt alone does not determine the addressee of
every nearby line. A literal `[Ari]` callout is a stronger clue that the line
addresses the player, though the surrounding scene still determines which
other lines are NPC-to-NPC.

Drawing Club, Group 2, `drawing_1` (init plus lines 1–7) is the first useful
example: there is no choice prompt, but the init directly calls `[Ari]`; the
later exchange is NPC-to-NPC, including the brotherly exchange between March
and Hayden. Added the three Bulgarian welcome forms to the init, corrected
Valen's comfort phrasing, and smoothed the brotherly lines without adding
player variants to NPC dialogue. The welcome's final clause was refined from
“У нас има какви ли не таланти” to “При нас има всякакви таланти” at the
player's request. The full merged structural QA passes; in-game layout is
still unchecked. Report: `.archive/qa-report-20261023-r7.json` (before this
wording-only adjustment; the gate is rerun below when needed).

## QA restart — 2026-10-17

The 1.0.8 first pass now covers all **44,241 catalog keys**: 43,852 values
differ from English and 389 remain unchanged (including technical strings and
short utterances). Coverage is not a claim of editorial quality. The local
`0.1.6-beta.1` ZIP predates the QA edits recorded here; rebuild it before an
in-game check of these lines. Nothing from this QA pass is published.

Local test build `0.1.6-beta.2` was packaged on 2026-10-18 from the current
work files and placed in the game's `MODS` directory in place of `beta.1`.
Its purpose is to inspect dialogue and button layout in-game; successful
packaging and AIM lint do not count as a visual check. The old `beta.1` ZIP
remains recoverable in `.archive/`.

Review one scene or coherent dialogue group at a time. Read the English source
and its neighboring branches first, then the Bulgarian result. Use official
in-game localizations only as secondary clues for ambiguities or omissions;
they may also be incomplete or mistaken. Ukrainian is not a routine reference
and is consulted only for a specific unresolved question. English remains
authoritative. Check meaning, speaker voice, approved names, `he/she/they`
agreement, technical markers, and whether the line fits on screen. Record a
scene as reviewed only after contextual and, where possible, in-game
inspection.

First focused pass: the unusual-tree opening with Eiland. Replaced the literal
“стар каменен градеж” with “стари каменни останки” and tightened three adjacent
lines. Corrected three instances of “Аделин” to “Аделайн”. Standardized
Hayden's and Juniper's written laughs to the existing signature guide; this
preserves their distinct vocal character. Automated checks still do not certify
how any of these lines wrap in the actual dialogue box.

Follow-up text and Caldarus's first conversation at the repaired shrine were
checked against the 1.0.8 English source. Smoothed the rite-of-passage joke,
his account of missing memories and Essence, and the offering instruction;
fixed the ungrammatical “С настоящето”. Preserved all `$...$` markup and the
two player-choice branches. These are source-context edits, not yet verified
in-game; line wrapping and visual emphasis still need checking there.

Caldarus memory wording: in
`Cutscenes/Story Events/the_unusual_tree_pt_2/the_unusual_tree_pt_2/6`, use
“Паметта ми и сега е замъглена”, not “умът ми”, “мислите ми”, or
“спомените ми”. The scene is about his inability to remember, and his later
`after_eiland_2h/2` line already says “паметта ми все още е твърде
замъглена”. Keep this wording consistent where the English refers to his
clouded memory, but translate specific *memories* as “спомени” when needed.
In the joking proverb at `the_unusual_tree_pt_2/13`, keep “съдбата ти да те
обвърже с дракон”: fate binds the player; it does not bind itself.

The early `full_restore` scene with Caldarus was checked against its complete
English dialogue and both player choices. Its returning magic now clears his
“паметта” consistently with the shrine scene. The player's “you've been
WATCHING me?” addresses Caldarus, so it must not use the player's
`he/she/they` gender branches; he is male. Smoothed the dragon-sight and
spell-granting lines without changing the spell markers. This scene still
needs an in-game check for wrapping and emphasis.

In the `post_earth_seal` scene, corrected “cared for” to “се грижили за”
instead of implying the Dragon Priestesses only guarded the gate; Caldarus's
uncertain recollection now says “паметта ми изневерява”. The spell name,
technical markers, and remaining lines were left unchanged. Source-context
review only; in-game layout remains unchecked.

The parallel `post_water_seal` scene was also checked in full. Its repeated
memory wording, spell markers, and seal instructions were retained; only the
literal “потокът от магия, който се е получил” was smoothed. No player-choice
gender branches occur in either of these two seal scenes. In-game layout is
still unchecked.

Deferred player-address review: Hayden's dream line
`Cutscenes/Heart Events/Children/Dream/great_bird_1_hayden/great_bird_1_hayden/16`
currently reads “Толкова си сладък човек!” for English “You're too cute!”.
Revisit its tone and player-gender wording with the surrounding dream scene;
do not treat March's “Толкова си сладък, Марч!” player prompt as the same case.

## In-game notes — 2026-10-18, local beta.2

Player tested with a female character, then uninstalled the mods. These are
playtest observations, not a claim that every line below has been verified in
context. Do not reinstall or modify the game as part of text QA.

- Gender/voice: Henrietta's greeting needs player-gender agreement; Holt's
  “поел старата ферма” is wrong for a female player. Eiland's archaeology
  “да ги дарите” needs the `he/she/they` address form. Review March's first-week
  warning and Reina's newcomer lines against the English and neighboring text.
- Early town: Dell's “собствена къщичка” sounds too diminutive. In the
  March/Ryis check-in, Landen should lead/direct projects despite having
  retired; inspect the word order in “не затова ли...” and the reply “Работи
  се по въпроса.” Balor's week-one supplies/business exchange needs context
  and tense review. The Dell/Luc/Maple best-friend joke repeats `[Ari]` and
  mishandles third-person player references; preserve the authors' joke while
  fixing the Bulgarian.
- Olric/Errol: the turn-in search is for a pickaxe, so “А, ето я!”, not “ето
  ни”. Remove the repeated “преди” in Olric's miner line, check the town
  blacksmith sentence, the stronger-pickaxe instruction, and March's brusque
  interruption. Translate Errol's former *Mine Foreman* consistently (existing
  lines use “бригадир”, not “надзирател”). Review Errol's museum/town-rank
  priorities and “Някои неща е по-добре да ги оставим на мира.”
- Items/UI: keep the deliberate player-facing name “Фураж” for `grass_seed`,
  despite the English source key/name. Its description should use natural
  Bulgarian (“основна храна”, not “основен фураж”). Try the full “Обобщение” in `misc_local/summary`;
  consider “Лягаш ли си?” for `misc_local/go_to_sleep` while preserving the
  short action button “Спи”. Verify both in-game. At the carpentry/workshop
  interface, the previously problematic buttons now resize with text in 1.0.8;
  no developer report is needed for that resolved issue.

Working-file disposition of this playtest pass: corrected Henrietta's and
Holt's gender-dependent lines; all three archaeology donation variants;
Dell's cottage; the March/Ryis check-in; Olric's pickaxe, former-miner and
Errol lines; Errol's former title (“бригадир”), priorities, and warning about
the Mines; Balor's week-one trade exchange; the Dell/Luc/Maple best-friend
joke; and the description of the item deliberately named “Фураж” (`grass_seed`).
Do not rename it literally as “Семена от трева”; `Grass Starter` remains a
separate planting item. Reina's early newcomer lines were checked and left
unchanged. The sleep prompt is now “Лягаш ли си?”; the action button remains
"Спи". `misc_local/summary` was trialed as “Обобщение” in a local build; the
player found the expanded button too cramped and requested a return to
“Обобщ.”. The sleep prompt and the
children's scene still need an in-game check. March's warning was smoothed
without changing his dismissive meaning. Olric's apology keeps the English
“He doesn't mean it” rather than inventing a different explanation for March.

The first `beta.2` ZIP predated this pass; it was replaced for local playtesting
after the corrections above. Do not treat older `beta.2` screenshots as a
visual test of newer wording.

## In-game notes — 2026-10-18, bridge and UI follow-up

- Rewrote Adeline's bridge-repair letter as a group planning the repair and
  inviting the player to meet at the bridge. Its arrival sentence now has
  `he/she/they` agreement; avoid hard-coding “срещнал” for the player.
- Simplified the `Your Mail` heading to “Поща”. Completed Caldarus's two
  truncated Essence lines (“ще намериш/намерите поне малко”).
- Acorn description is now “Плод на дъба”; retained “Ново отключване!” as a
  short, context-independent UI label. Furniture/pickaxe tutorial copies now
  say “С внимателен удар...” rather than a nominalized phrase.
- The inn's dynamic soup sentence now says “Днес сервират...” and the source
  soup kind is “супа минестроне”. The old Bulgarian value was correctly spelled
  “минестроне”; the reported on-screen “минестроене” may be a visual/font issue
  and needs a fresh in-game check.
- Three clothing names now use “Приключенски ...”. In the bridge cutscene,
  corrected only Ryis's own “готов”, plus Balor's miracle/wagon sentences and
  the stone-and-timber price wording. Stone/wood are materials here; changing
  them to plural rocks/trees would change the meaning.
- Elsie's Frederick/tights joke now reads naturally while retaining the joke.
  The `Summary` button was restored to “Обобщ.” after the player saw that the
  expanded button made “Обобщение” cramped. Do not pad with leading/trailing
  spaces without a deliberate UI test.
- Rebuilt the generated localization tables and the local `0.1.6-beta.2` test
  ZIP after this pass, then checked the ZIP's letter, UI, item, and dialogue
  values before placing it in `MODS`. The game installation itself was not run.

## In-game notes — 2026-10-19, opening and NPC dialogue

- Day-zero prompts now address Adeline with `ѝ`, and the roughing-it response
  has all three forms while conveying “managing without comforts”.
- Maple's Capital question now uses `ходил/ходила/ходили ли си/сте`. Dell's
  ghost reply is “И от чудовища!”. The old-farm greeting stays future-facing:
  its English source asks who is moving in, before the player settles there.
- Holt's line keeps a cow pun (“Муу-же би ти?”) while matching the move-in
  question. Terithia's greeting now branches `кой/коя/кои` by player form.
  Landen's introduction says Lady Adeline “ни разказа”, as a completed report.
- Replaced the literal well pun with “Е, я виж ти... кладенец!” and rewrote
  Henrietta's chicken joke with the neutral pet name “пиленце”.
- Standardized 62 work-file references to the inn as `Ханът „Спящият дракон“`
  / `хана „Спящият дракон“`, according to sentence grammar.
- The reported `6 d` has no matching literal in the Bulgarian work or generated
  translation tables. Catalog crop descriptions describe repeat harvests every
  3 days; exact plant/screenshot is needed to identify the separate UI value.

## Historical coverage checkpoint (superseded)

Against the 1.0.8 catalog of **44,241 keys**, with **15,406** translated
(**34.8 %**) and 28,835 English fallbacks. The figure moves with every batch
group; `python tools/bg_batch.py list` reports it per batch, and
`python tools/rebuild_bg_package.py --check` reports it for the shipped package.

Work is organised by `docs/bg-translation-batch-plan.json`: 66 non-overlapping
batches across six play-visibility waves. Batch identity is frozen, so a finished
batch keeps its key list and work-file name. `translation/notes/batch_agent_guide.md`
records the translation and review contracts and the decisions the first pilot
group settled.

Two coverage figures matter, and they answer different questions:

| Figure | Value | What it means |
| --- | ---: | --- |
| Catalog coverage | 15,406 / 44,241 (**34.8 %**) | How much of the game a player sees in Bulgarian. |
| Plan progress | 6,421 / 35,256 (**18.2 %**) | How much of the work still outstanding when the plan was frozen is done. |

The plan deliberately covers only the keys that were untranslated when it was
frozen, so the two figures differ by the 8,985 keys that already shipped. That
split is verified rather than assumed: every batch key exists in the current
catalog, no key sits in two batches, and **all 8,985 unplanned keys are
translated**, so no untranslated key can fall outside a batch.

## Workflow

1. GPT prepares a source-grounded translation batch.
2. The batch is checked for placeholders, markers, terminology, meaning,
   character voice, and natural Bulgarian.
3. A dedicated `they` pass checks the whole sentence, not only the tagged word.
4. The batch is compared with earlier translations and the glossary.
5. Only after manual review is it marked `reviewed` here.

The ongoing QA pass uses a temporary merge of all current files in
`translation/work/`, produced by `tools/build_bg_overlay.py`. The merged
output is checked with `tools/qa_bg_translation.py`; the old generated package
must not be used as the current QA input because it contains only an earlier
snapshot. The QA tool separates exact English fallbacks, structural errors,
semantic review candidates, gender-token style candidates, and line-length
warnings. Both tools are tracked project files on branch `temp-translation`.

## Player-variant token standard

When a line depends on the player's gender or number, keep the complete
player-dependent phrase in one grouped token:

```text
<he>...</he><she>...</she><they>...</they>
```

This is the preferred form because it makes search, QA, and possible future
extension easier. Multiple groups are allowed only when separate agreement
choices are genuinely required for natural Bulgarian.

## Scope status

| Area | Translation present | QA status | Notes |
| --- | --- | --- | --- |
| Juniper banked dialogue | Yes | Reviewed / conductor pass 1 | Context, voice, terminology, and gender grouping checked; advisory checker candidates accepted where structurally valid. |
| Juniper gifts | Yes | Reviewed / conductor pass 1 | Gift terminology, tone, and player variants checked. |
| Juniper market | Yes | Reviewed / conductor pass 1 | Puns, item markers, terminology, and voice checked. |
| Juniper museum | Yes | Reviewed / conductor pass 1 | Lore, canonical item markers, and terminology checked. |
| Juniper dates/relationship/marriage | Yes | Reviewed / conductor pass 1 | Agreement, context, grouped-token structure, and voice checked. |
| Josephine | Yes | Complete for current QA cycle | Banked dialogue 01–04, gifts, market 01–02, and museum dialogue reviewed; corrected one missing greeting variant and one punctuation artifact. Remaining global QA candidates are not Josephine-specific blockers. |
| Elsie | Yes | Reviewed / conductor pass 1 | Main, gift, market, and museum dialogue checked for context, voice, terminology, semantic accuracy, and player variants. |
| Eiland | Yes | Partial / historical QA | Must be audited against current rules and glossary. |
| Seridia | Yes | Not started | Present in the source catalog, but no Seridia work file exists; package entries are still English fallback. Approximately 1306 source keys are available for a future translation-only pass. |
| Celine early banked dialogue | Yes | Complete for current QA cycle | Full file pass completed; corrected missing player-variant branches, punctuation, awkward phrasing, and legacy translation errors. TOML and automated QA checks pass. |
| Celine dates | Yes | Complete for current QA cycle | Bathhouse, beach, deep-woods picnic, gem cutting, inn-meal, park, and post-baby date lines reviewed; direct-address variants and obvious grammar issues corrected. |
| Dell market dialogue | Yes | Complete for current QA cycle | Market lines reviewed against English; added missing player-address variants for direct questions. `Зорел` remains feminine (`най-яката`). |
| Dell museum dialogue | Yes | Complete for current QA cycle | Museum lines reviewed; corrected missing player variants in donation/bringing/catching lines, fixed singular `Светкавично водно конче`, and kept `Драконова стража` as the organization name. |
| Dell main dialogue and gifts | Yes | Complete for current QA cycle | Main banked and gift lines reviewed; corrected player variants, token boundaries, and punctuation. Remaining automated candidates are contextual false positives (`ще те наричаме` and a non-player character subject). |
| Hemlock gifts and museum dialogue | Yes | Complete for current QA cycle | Gift and museum batches reviewed; added missing `казваш/казвате`, `Познаваш ме/Познавате ме`, and `теб/вас` variants. Museum phrasing checked; no other certain corrections found. |
| Hemlock main and market dialogue | Yes | Complete for current QA cycle | Main dialogue files 01–03 and Market files 01–02 reviewed; corrected player variants, imperative forms, item/location inflection, and one awkward sentence. Remaining line-length warnings are informational. |
| Errol | Yes | Complete for current QA cycle | All seven work files covering the 175 current Errol dialogue keys reviewed; corrected missing player-address variants, imperative forms, and `ти/ви`/`теб/вас` agreement. Remaining automated candidates are false positives for non-player subjects or item descriptions. |
| Caldarus | Yes | Partial / translation in progress; QA complete for current work | QA complete for the 436 currently translated keys in `bul_caldarus_statue_general_early.meta.toml`, `bul_story_caldarus_essence_follow_up.meta.toml`, and `bul_story_mines_caldarus_recovery.meta.toml`. No stale extras remain; 2554 current Caldarus keys are still untranslated and require a later translation pass. |
| Items, quests, UI, tutorials | Yes | Partial / historical QA | Check terminology drift and source coverage. |

## Where to resume

Work stopped for budget after wave D was finished and wave E had started. The
tree is clean, the gate passes, and the release package builds and passes the AIM
lint and seam check, so nothing needs repairing before the next batch.

**State:** 25,948 of 44,241 keys translated (**58.7 %**), 31 of 66 batches with a
work file. Wave D is complete; waves E and F remain, 17,706 keys.

**Resume with these three steps:**

1. `python tools/bg_batch.py list` to see which batches are `partial`, which are
   `pending`, and the current coverage.
2. Export a bundle immediately before launching its agent, never earlier:
   `python tools/bg_batch.py export <batch_id>`. Bundles are snapshots of the
   glossary and voice notes and go stale.
3. Launch a translator with **two batches at a time**, one after another, and one
   reviewer per **three** batches. The prompts that worked are the same shape as
   the ones recorded in `docs/translation-qa-ledger.md` and
   `mods/bulgarian-localization/translation/notes/batch_agent_guide.md`.

**Already-partly-done batches:** `bul_dialogue_bank_march_01` holds 229 of 682
keys; its `output.jsonl` keeps them, so a returning translator appends the
remaining 453 rather than starting over. `bul_dialogue_bank_adeline_02`,
`bul_dialogue_bank_balor_02`, `bul_dialogue_bank_caldarus_02` and
`bul_dialogue_bank_march_02` have no output at all and start fresh.

**After each group:** `python tools/rebuild_bg_package.py`,
`python tools/bg_batch.py gate`, then commit. The gate ends with a single
`GATE: PASS` or `GATE: FAIL` line naming the check that failed; read that line.

## How the remaining waves are staffed

The pilot ran one translator and one reviewer per batch. That produced roughly
**395 corrections across nine reviewed batches**, or about **4.4 corrections per
100 translated lines**, which is what per-batch review buys. It also doubled the
agent count, so from wave D onward the owner chose a cheaper shape:

- **One translator may carry two batches**, doing them one after another and
  writing one `output.jsonl` per batch. The rules, glossary, and voice notes are
  the fixed part of every bundle, so paying that context once instead of twice
  is the cheapest saving available.
- **One reviewer covers a group of three batches** instead of one batch. That
  cuts review volume to about a third while keeping a human-level semantic pass
  over every line, which the mechanical gate cannot do.
- **A final QA pass per wave** closes the wave, on top of the automated gate.
- The gate itself stays free: `python tools/bg_batch.py gate` runs
  `build_bg_overlay`, `qa_bg_translation`, the font coverage check, the name
  check, and the request-writer gender check locally.

Because the plan orders waves by how much of them a player sees, stopping at any
wave boundary leaves a coherent game: waves A through D cover character
creation, menus, catalogs, quests, mail, the request board, and ambient speech,
and only then do the per-character banks and cutscenes follow.

### Throughput and the remaining budget

Two rules keep the pipeline moving:

- **Re-export a bundle immediately before launching its agent.** Bundles are
  snapshots: the glossary and the voice notes keep growing, and a bundle made a
  few rounds earlier ships without them. One translator received a set of inn
  scenes with no voice guidance at all and had to reconstruct the register by
  hand.
- **Never edit a work file a running agent is editing.** Hand a reviewer the
  fixes to make instead, as was done with the twelve participle defects.

Measured over waves A through D, six concurrent agents land between two and
three thousand keys per round. At that rate the 24,261 keys still outstanding
need roughly ten more rounds.

## The `си` plus participle check and its false positives

`participle_gender_candidates` finds lines where `си` plus a past participle, or
`си` plus a gendered adjective, fixes the player's gender without a variant
group. It is a recall-first check, so roughly half of what it reports is not a
defect. Three patterns account for the noise:

- **Impersonal constructions.** `Човек би си помислил…` and `би си помислил`
  mean "one would think" and have no subject at all. Reviewers flagged two of
  these on the `super_smart_frog` and Celine `cleanliness` lines.
- **Address to someone other than the player.** `Надявам се, че не си въвлякъл
  [Ari] в някоя от схемите си, Ейланд.` talks to Eiland, not to the player, so
  the masculine form is right.
- **Address to a non-player character.** Hayden scolding Henrietta with `не
  можеш да си носител на награди` follows the chicken, not the player.

A real report is a line where the second-person subject is the player. Those
need either a neutral rewrite, which is preferred when the sentence survives it,
or one grouped token when the perfect tense forces the participle to agree.

## Open decisions

### Plain `ти` address versus the they/them choice

The QA report lists about 780 translated lines that address the player with an
ordinary second-person singular verb and no `he/she/they` group, such as
`Искаш да знаеш повече за ...?` or `Чух, че помогна на приюта`. They come from
the recall-oriented `gender_review_candidates` section.

Two readings are possible:

1. The address form follows the pronoun choice, so a player who picks
   `Те / Тях` should be addressed with `вие` forms throughout. On this reading
   every one of those lines is a defect and needs a grouped token or a plural
   rewrite.
2. The pronoun choice only governs grammatical agreement where a gendered or
   plural form actually appears. `искаш` carries no gender and no number
   marking, so it serves all three choices, and a line only needs a group when
   the sentence would otherwise be ungrammatical. On this reading the queue is
   mostly working as intended.

The evidence leans to the second reading. Reviewers of three separate batches
examined the queue and left the plain `ти` lines in place, and the corpus
carries more than 850 such lines across 165 work files, including batches that
were reviewed line by line. Every line confirmed as a real defect so far was one
where a participle or a plural form made the sentence ungrammatical for
`they/them`; those are now covered by `participle_gender_candidates`, which is
down to four confirmed false positives.

The decision is the terminology owner's. Until it is made, do not mass-edit the
queue: 780 lines is a large change, and the second reading is the current
practice.


- `Monster Powder`: temporarily prefer `Прах от чудовище`; compare against the
  item name `Чудовищен прах` before finalizing the glossary rule.
- `Wintergreen`: approved project spelling is `гаултерия`; keep it consistent
  in glossary, item names, and dialogue unless a later source-grounded choice
  requires a contextual form such as `плод на гаултерията`.
- `Acolyte` / `devotee` / `follower`: distinguish religious/lore meaning from
  ordinary following and document the approved Bulgarian forms.
- `Wheedle`: current approved name is `Уийдъл`; preserve deliberate jokes such
  as `Greedle`/`Weasel` only when they are source-supported wordplay.

## Review labels

- `translated`: a work file exists.
- `automated-checked`: syntax, markers, or structural checks passed.
- `voice-checked`: character voice and tone reviewed.
- `terminology-checked`: glossary and earlier usage reviewed.
- `they-checked`: all relevant plural/agreement changes reviewed.
- `reviewed`: all applicable checks above completed by the conductor.

## Initial findings from the current audit

- **Added — `#...#` is emphasis, and its payload is translated.** Eight 1.0.8
  strings wrap a shouted or stressed span in hash signs. The shipped Russian and
  French translations translate the payload (`#FIRE#` → `#ОГОНЬ#`, `#CRACK#` →
  `#ХРЯСЬ#`), and Spanish paraphrases and drops the markers. Leaving English
  inside the markers is a defect, not a convention. The six catalog strings that
  appeared to keep English payloads were simply still untranslated fallbacks.
- **Added — `си` plus a past participle silently fixes the player's gender.**
  `ако още не си ходил там` cannot serve the they/them selection and is wrong for
  a female player. The QA report now lists these as
  `participle_gender_candidates`. Neutralise the clause, or branch it:
  `си ходил` / `си ходила` / `сте ходили`. A line whose subject is another
  character is legitimate and must be left alone, which is why this is a review
  candidate rather than a failure. The pattern also covers a short pronoun
  between the auxiliary and the participle, as in `си ѝ занесла`.
- **Added — when the participle's subject is the player, the speaker's gender is
  irrelevant.** Four lines were wrongly feminised during the mail review because
  the speaker was a woman, while the sentence actually reported what the player
  had done. Branch those on the player's gender.
- **Added — tier numbers are Arabic.** `Hammer Timing II` becomes `Работен
  ритъм 2`. The shipped Spanish localization does the same, and the project
  already used `Степен 1..6`. Cyrillic lookalikes are rejected: `І` renders like
  `I`, but `IV` has no acceptable Cyrillic form because `Ѵ` is archaic.
- **Added — grid sizes keep the `NxN` form.** `3x3`, `3x6`, `6x6`, and `1x3`
  are sizes, not products, and the QA allowlist accepts them. Damage multipliers
  use `×` with a decimal comma: `1,25×`.
- **Added — times of day use the 24-hour clock.** `8pm` becomes `20:00 ч.`;
  French and Spanish also switch format, only Russian keeps `8 вечера`.
- **Added — multi-line values must not lose a break.** 177 of the 354 mail keys
  contain `\n`. The batch bundle lists every such key with its break count, and
  the validator rejects a value with fewer breaks than the source.
- **Added — brand and track names stay as they are.** `Nintendo`, `PlayStation`,
  `Xbox`, and the Japanese track `Tsukihotaru` are identical in the shipped
  French, Russian, and Spanish translations.
- **Corrected — Eiland romantic `eiland_post_8h_romantic_0/3`:** the source
  explicitly says that Eiland sees the person he cares about every day. The
  Bulgarian line now preserves that meaning with one grouped object variant:
  `да <he>го виждам</he><she>я виждам</she><they>ви виждам</they>`.
- **Reviewed — Juniper marriage `morning_0/2`:** after checking the exchange
  `Добро утро` → `Спа ли добре?`, the line was rewritten as one grouped token:
  `Аз определено спах чудесно, щом ти беше до мен` / `... щом бяхте до мен`.
  This preserves the affectionate meaning while sounding natural for Juniper.
- **Not a defect by itself:** the gender checker reports lines with a large
  shared prefix/suffix. These are review candidates only; a single grouped
  token is often exactly the desired structure.
- **Semantic/style candidate — Juniper market `market_zorel_1/init`:** the
  source asks which *genre* of `$Song Crystal$` Dozy would prefer, while the
  current line begins `Какъв $Музикален кристал$...`. Verify whether the
  Bulgarian should explicitly retain `жанр`, so the question is about musical
  style rather than which item to choose.
- **Reviewed — Juniper market `market_zorel_1/init`:** retained the established
  `Музикален кристал` term and added `жанр музика` only to make this dialogue
  question natural and clear. This does not establish that individual crystals
  have formal in-game genres.
- **Reviewed — Wheedle spelling:** five Juniper lines used `Уидъл` even though
  the glossary, NPC name, and the rest of the dialogue consistently use
  `Уийдъл`. The five occurrences were normalized to the approved spelling.
- **Reviewed — UI/item terminology pass:** `Pet` as an action is now `Погали`,
  while the noun/default name remains `Любимец`; `Inspect` is `Преглед`,
  `Pin Spell` is `Закачи`, and the short summary label is `Обобщ.`. The
  natural-material and item fixes are `Парче естествено стъкло`, `Рог от бик`,
  and `да убие мигновено`.
- **Reviewed — Essence Bat terminology:** the creature is a named monster,
  not an adjective meaning “essential”; the approved form is `прилеп на
  есенцията`, plural `прилепи на есенцията`, used consistently in drops and
  pet-skin names/descriptions.
- **Reviewed — grouped-token cleanup:** the Juniper reagent question,
  rosewater-bath greeting, and ancient-royal-scepter museum line were each
  consolidated into one complete `<he>/<she>/<they>` group. The branches were
  balanced before and after the edit; this is a structural cleanup, not a
  change to the intended meaning.
- **Reviewed — Juniper museum item markers:** four dialogue references did not
  match the canonical item names: `Древен кралски скиптър`, `Мъглена пеперуда`,
  `Димна пеперуда`, and `Пеперуда на залеза`. The museum dialogue was aligned
  with those item names, including the surrounding Bulgarian agreement.
- **Reviewed — Juniper banked grouped tokens:** several bathhouse/register
  lines whose alternatives all addressed the same player were consolidated to
  one complete triple token. No independent agreement choice was lost.
- **Reviewed — remaining seven Juniper banked multi-groups:** all seven were
  confirmed to address the same player throughout the line and were
  consolidated into one complete triple token. The `they` variants retain
  plural agreement in every affected verb/pronoun.
- **Reviewed — Juniper gifts:** the `Fog Orchid` line was aligned to the item
  name `Мъглива орхидея` with matching singular agreement, and `Witch Queens`
  was normalized to the established `кралиците-вещици`. Other checked gift
  item names were already consistent, including Newt, Water Chestnut Fritters,
  Middlemist, Nettle, and Monster Powder (still provisional as documented).
- **Reviewed — Juniper market:** the Wheedle `Fast Food` reference was aligned
  to the canonical marker text `Бърза храна`, and the predicate was corrected
  to feminine agreement: `изглежда изкушаваща`.
- **Reviewed — Juniper relationship files 01–10:** corrected the two basement
  lines that mistranslated `couldn't resist ... one last time` as an inability
  to resist a conversation/seeing someone. They now express the intended
  meaning naturally: one more chat in the best-friend line and one more visit
  in the romantic line. Also fixed a pregnancy line that mixed singular `ти`
  with plural `можете`.
- **Reviewed — Juniper relationship files 11–20:** consolidated the snowy
  morning line's two dependent player-address groups into one complete triple
  token. No additional certain translation error was found in this batch.
- **Reviewed — Juniper relationship files 21–29:** no certain semantic error
  was found in the workstation, post-wedding, best-friend, or romantic batches.
  The snowy/hand-holding and other dependent address groups remain structurally
  valid; voice candidates such as the `сладурство` joke were kept as deliberate
  character humor.
- **Status — Juniper:** first conductor QA pass complete across banked, gifts,
  market, museum, date, and relationship/marriage dialogue. The advisory
  gender-checker warnings are retained as accepted structural candidates, not
  open defects.
- **Status — Josephine:** conductor review started, but token audit is still
  pending. The current inventory is 169 work values, of which 39 already have
  player-variant branches and 130 are unbranched. The 130 are candidates for
  contextual review, not an instruction to add tokens mechanically.
- **Josephine token-audit rule:** an unbranched line is not automatically
  gender-neutral. If it addresses the player, check whether its singular
  `ти`/verb/pronoun forms need a plural or polite `ви`/verb/pronoun branch for
  `they`, even when the he and she text would be identical.
- **Reviewed — Josephine museum terminology:** `Призрачна гъба` is retained as
  the preferred short, game-facing term for `$Spirit Mushroom$`. The glossary,
  museum line, forage item, and spirit-mushroom tea name now use it
  consistently; no player variant was needed in the museum batch.
- **Reviewed — Josephine liked flower gift:** the discourse opener `You know,`
  rendered as `Знаеш ли` is an actual player-facing address in Bulgarian, so
  it now has the minimal `Знаеш ли/Знаете ли` branch. The rest of the line is
  shared naturally.
- **Dialogue-branch QA rule — follow the topology:** numbered dialogue keys are
  not always one linear sequence, and a prompt may appear directly under
  `init` or after any numbered line. Trace each prompt's actual follow-up
  branch in the source, including all consecutive replies before the next
  prompt. In the Eiland dragonsworn block specifically, technical
  `prompts/0` is displayed as prompt 1 and its first NPC continuation is
  `/4` (`/4_eog` in that state branch), followed by `/6`, `/8`...; technical
  `prompts/1` is prompt 2 and its first NPC continuation is `/5` (`/5_eog`),
  followed by `/7`, `/9`.... These numbers are node identifiers, not a
  universal response numbering scheme. Use this even/odd pattern only for
  this verified block. The `_n` and `_eog` suffixes identify alternate
  authored state branches; they are not prompt numbers.
- **Reviewed — Drawing Club, Group 2, `drawing_3`:** checked the complete
  exchange. The opening addresses `[Ari]`; March's drawing feedback addresses
  Hayden; the later comments and Hayden's reply are directed among the club
  members, not automatically at the player. Updated the drawing compliment,
  advice, character-growth joke, and plural group address accordingly. The
  game's English source and French comparison were used; French served only
  as a secondary clue. Structural/package gate passes; visual in-game check is
  still pending.
- **Reviewed — Drawing Club, Group 2, `drawing_4`:** corrected the `traps`
  pun to refer to Olric's trapezius muscles, not animal traps; localized the
  chicken's wing joke and cluck; and rewrote the lines about Hayden's sketches
  and overthinking to preserve their sense. Hayden's group-directed thanks
  remain plural, while his closing `[Ari]` question is naturally gender-neutral.
  English source and French comparison consulted, with French secondary only.
  Structural/package gate passes; visual in-game check is pending.
- **Reviewed — Inn Keepers, Group 2:** corrected `thick as thieves` from the
  misleading comparison “като две капки вода” to “май са неразделни”; added
  the polite/plural `they` form to Josephine's direct question to the player.
  Smoothed Maple's `shush` line to “да пазя тишина”. The other two lines were
  retained after checking them against the English source. Structural/package
  gate passes; visual in-game check is pending.
- **Reviewed — Balor's Gate, Group 2 (`balors_gate_1`–`balors_gate_4`):**
  smoothed the role-play introductions and the joke explaining the Dragonhawk
  name; corrected Brightclaw's direct line to her mother from plural to
  singular; changed “елфийка” to “елфка”; named the fanciful class “Рицар
  Дракон-Еднорог”; fixed the mother's feminine Warlock title; and clarified the
  Dragonhawk's reaction, Lord Blood's awkward fall/conversation, and the
  request to say the line in Lord Blood's voice. The rest of the four linked
  scenes was checked against English and retained. Package/token gate passes;
  visual in-game check is pending.
- **Reviewed — Board Games, Group 3 (`board_games_1`–`board_games_4`):**
  corrected the jester's cap, Eiland's elliptical “But I have” reply, and the
  descriptions of the reformed thieves' guild and their retaliation; smoothed
  the game's “riveting”/“storied history” lines; and repaired the tea and
  river-washed artifact exchange. The other lines were checked in sequence
  and retained. Package/token gate passes; visual in-game check is pending.
- **Reviewed — Balcony, Group 2, `balcony_2`:** changed the “best frog” phrasing
  to make clear they are imagining people as frogs; smoothed the animal and
  simple-life descriptions; and added plural-address variants where Ari is
  directly addressed. In Errol's follow-up, corrected the pointing detail and
  added the missing player-address variants. The joke about Errol's legs is
  addressed to the assembled group, so it remains plural. English source and
  French comparison consulted, with French secondary only. Structural/package
  gate passes; visual in-game check is pending.
- **Reviewed — Balcony, Group 2, `balcony_3`:** followed the two response
  branches: the children are already half-pirates; Elsie is the adventurous
  siren. Corrected Nora and Dell to feminine pirate roles, clarified the
  tricorn-hat and sea-captain lines, and added plural-address variants for
  direct questions to `[Ari]`. English source and French comparison consulted,
  with French secondary only. Structural/package gate passes; visual in-game
  check is pending.
- **Reviewed — Balcony, Group 2, `balcony_4`:** corrected the inn's “full
  house,” naturalized Terithia's request to play along, and replaced the
  literal “wardrobe” with the intended sorcerer outfit. The Celine follow-up
  now makes clear Juniper was unusually happy about the refusal; Hayden's
  assistant gender and Celine's feminine pirate/sorcerer references were
  checked. Added `[Ari]` plural-address variants where directly addressed.
  English source and French comparison consulted, with French secondary only.
  Structural/package gate passes; visual in-game check is pending.
- **Reviewed — Balcony, Group 2, `balcony_1`:** corrected the opening to
  address Juniper and `[Ari]` together; removed an unsupported feminine
  first-person ending; added the polite/plural `they` variants to explicit
  player-address lines; and clarified Reina's cooking and Hayden's farming.
  Reina's follow-up says only that they asked about recipes for an island; the
  separate Hayden follow-up specifies a deserted island. No line establishes
  that Reina knows which island, so her wording remains indefinite (`някакъв
  остров`).
  English source and French comparison consulted, with French secondary only.
  Structural/package gate passes; visual in-game check is pending.
# 1.0.9 migration QA

Compared the 1.0.9 official localization key sets with the 1.0.8 catalog.
Added and reviewed 163 keys in `bul_109_additions.meta.toml`, including
technical placeholders. Corrected the touchscreen label after comparing
`fiddle/misc_local.toml`, and checked the generated package against the work
files. The structural gate passes with 44,404 keys and no missing keys,
placeholder mismatches or unsupported pronoun tags.

The available legacy archive is a backup, not a verified pristine 1.0.8
snapshot. Comparison of shared fiddle and conversation TOML resources found
changes in misc labels and tutorial metadata. The tutorial English text
comparison found no changed titles or step text. This does not establish
that all GML or mist-script strings are unchanged. Those and in-game visual
checks remain open. The 405 values identical to source include punctuation,
tokens, names and technical placeholders; the unchanged-value count is not
a translation completion percentage.

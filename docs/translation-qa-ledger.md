# Translation QA ledger

This is the working ledger for the Bulgarian localization. It records scope
and decisions; it is not a claim that a batch is final merely because it has a
translation or QA commit.

## Current coverage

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

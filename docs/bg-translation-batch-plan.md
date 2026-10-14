# План за батчове — българска локализация (source 1.0.8)

Генериран с `tools/plan_bg_batches.py` от каноничния source catalog и
непреведените ключове в `translation/work/`. Батчовете не се застъпват
по ключове; всеки батч е един нов work файл.

- непреведени ключове: **35,256**
- знаци източник без технически маркери: **~1,788,713**
- батчове: **66** (цел ≤ 35,000 знака на батч)

Пълният списък с ключове е в `docs/bg-translation-batch-plan.json`.

## Работен цикъл за всеки батч

Инструментът е `tools/bg_batch.py`:

```powershell
python tools/bg_batch.py list                     # състояние на всички батчове
python tools/bg_batch.py export bul_quests_01    # входен пакет в .archive/batches/
python tools/bg_batch.py apply bul_quests_01 --input .archive/batches/bul_quests_01/output.jsonl
python tools/bg_batch.py gate                    # build_bg_overlay + qa_bg_translation
```

1. `export` пише `input.json` (точните ключове с английския източник) и
   `context.md` (правила, релевантен глосар, гласови бележки, вече преведени
   редове от същата зона).
2. Преводаческият агент пише `output.jsonl` — по един `{key, value}` на ред,
   добавяйки на порции, така че нищо да не се губи.
3. `apply` валидира: ключовете са точно от батча, всички са в source
   каталога, стойностите не са празни, не са равни на английския източник и
   техническите маркери съвпадат. Чак тогава пише work файла.
4. Отделен review агент проверява `they` съгласуване, терминология, глас и
   смисъл, и коригира директно в work файла.
5. `gate` пуска пълния QA върху обединението на `translation/work/`.

Батчовете не се застъпват по ключове, така че няколко агента могат да
работят паралелно, стига да не пипат чужди work файлове.

## Обобщение по вълни

| Вълна | Батчове | Ключове | Знака |
| --- | ---: | ---: | ---: |
| A — създаване на герой, менюта, уроци, умения, каталози | 1 | 843 | 24,712 |
| B — каталози: предмети, същества, места | 4 | 3,426 | 99,045 |
| C — куестове, поща, дъска за заявки, ферма | 6 | 2,750 | 166,914 |
| D — обща, фонова и фестивална реч | 16 | 8,329 | 458,019 |
| E — банки с реплики по персонаж | 26 | 12,882 | 706,050 |
| F — катсцени | 13 | 7,026 | 333,973 |
| **Общо** | **66** | **35,256** | **1,788,713** |

## A — създаване на герой, менюта, уроци, умения, каталози

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_catalog_misc_01.meta.toml` | 843 | 24,712 | catalog+prose | perks/a_day_well_spent, perks/a_way_to_the_heart… |

## B — каталози: предмети, същества, места

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_catalog_misc_02.meta.toml` | 511 | 12,430 | catalog+prose | items/fish, ranching/animals… |
| 2 | `bul_items_furniture_01.meta.toml` | 1,215 | 34,472 | prose | items/furniture/animated_set, items/furniture/artifact_replica_set… |
| 3 | `bul_items_furniture_02.meta.toml` | 1,092 | 33,736 | catalog+prose | items/furniture/explorer_set, items/furniture/fall_set… |
| 4 | `bul_items_furniture_03.meta.toml` | 608 | 18,407 | prose | items/furniture/rustic_cabin_set, items/furniture/shooting_star_set… |

## C — куестове, поща, дъска за заявки, ферма

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_catalog_misc_03.meta.toml` | 405 | 21,930 | prose | letters/the_smell_of_drying_ink, letters/the_stele… |
| 2 | `bul_conversations_fetch_quests.meta.toml` | 572 | 28,350 | prose | Conversations/fetch_quests |
| 3 | `bul_conversations_threads.meta.toml` | 290 | 18,788 | prose | Conversations/Threads |
| 4 | `bul_letters.meta.toml` | 354 | 34,810 | prose | letters/a_birdhouse, letters/a_change_of_greenery… |
| 5 | `bul_quests_01.meta.toml` | 628 | 34,972 | prose | quests/crown_quests, quests/crown_registry… |
| 6 | `bul_quests_02.meta.toml` | 501 | 28,064 | prose | quests/fetch_quests/request_for_singing_katydid, quests/fetch_quests/request_for_smallmouth_bass… |

## D — обща, фонова и фестивална реч

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_conversations_festival_lines_01.meta.toml` | 650 | 34,274 | prompts+prose | Conversations/Festival Lines/Adeline, Conversations/Festival Lines/Balor… |
| 2 | `bul_conversations_festival_lines_02.meta.toml` | 346 | 17,152 | prose | Conversations/Festival Lines/Maple, Conversations/Festival Lines/March… |
| 3 | `bul_conversations_friday_night_at_the_inn_01.meta.toml` | 448 | 30,581 | prose | Conversations/Friday Night at the Inn/Group 3, Conversations/Friday Night at the Inn/Group 4 |
| 4 | `bul_conversations_friday_night_at_the_inn_02.meta.toml` | 390 | 28,970 | prose | Conversations/Friday Night at the Inn/Group 1, Conversations/Friday Night at the Inn/Group 2 |
| 5 | `bul_conversations_friday_night_at_the_inn_03.meta.toml` | 454 | 22,178 | prose | Conversations/Friday Night at the Inn/Group 5, Conversations/Friday Night at the Inn/Post_FNATI |
| 6 | `bul_conversations_general_dialogue_01.meta.toml` | 691 | 33,845 | prose | Conversations/General Dialogue/birthday_anticipation, Conversations/General Dialogue/break_up… |
| 7 | `bul_conversations_general_dialogue_02.meta.toml` | 694 | 30,841 | prose | Conversations/General Dialogue/wedding_planning |
| 8 | `bul_conversations_general_dialogue_03.meta.toml` | 567 | 28,158 | prose | Conversations/General Dialogue/anniversary, Conversations/General Dialogue/ari_birthday… |
| 9 | `bul_conversations_group_conversations_01.meta.toml` | 580 | 34,782 | prose | Conversations/Group Conversations/Adeline_Balor, Conversations/Group Conversations/Adeline_Balor_Celine_Hemlock_Reina… |
| 10 | `bul_conversations_group_conversations_02.meta.toml` | 584 | 34,605 | prompts+prose | Conversations/Group Conversations/Elsie_Terithia, Conversations/Group Conversations/Elsie_Valen… |
| 11 | `bul_conversations_group_conversations_03.meta.toml` | 545 | 34,381 | prose | Conversations/Group Conversations/Balor_Juniper_Valen, Conversations/Group Conversations/Balor_Landen… |
| 12 | `bul_conversations_group_conversations_04.meta.toml` | 590 | 34,083 | prose | Conversations/Group Conversations/Celine_Valen, Conversations/Group Conversations/Dell_Elsie_Luc_Maple… |
| 13 | `bul_conversations_mixed_01.meta.toml` | 630 | 31,960 | prose | Conversations/flavor_text, Conversations/General Dialogue/mistril_rank… |
| 14 | `bul_conversations_mixed_02.meta.toml` | 590 | 27,122 | prose | Conversations/Post Endgame Scene Lines, Conversations/family_planning |
| 15 | `bul_conversations_mixed_03.meta.toml` | 298 | 13,489 | prose | Conversations/Group Conversations/March_Ryis, Conversations/Group Conversations/March_Terithia… |
| 16 | `bul_conversations_tutorial_dialogue.meta.toml` | 272 | 21,598 | prose | Conversations/Tutorial Dialogue |

## E — банки с реплики по персонаж

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_dialogue_bank_adeline_01.meta.toml` | 564 | 26,348 | prose | Conversations/Bank/Adeline/Relationship Lines |
| 2 | `bul_dialogue_bank_adeline_02.meta.toml` | 433 | 24,449 | prose | Conversations/Bank/Adeline/Banked Lines, Conversations/Bank/Adeline/Date Lines… |
| 3 | `bul_dialogue_bank_balor_01.meta.toml` | 490 | 27,659 | prose | Conversations/Bank/Balor/Banked Lines, Conversations/Bank/Balor/Date Lines… |
| 4 | `bul_dialogue_bank_balor_02.meta.toml` | 511 | 26,269 | prose | Conversations/Bank/Balor/Relationship Lines |
| 5 | `bul_dialogue_bank_caldarus_01.meta.toml` | 466 | 31,158 | prose | Conversations/Bank/Caldarus/Banked Lines |
| 6 | `bul_dialogue_bank_caldarus_02.meta.toml` | 465 | 27,202 | prose | Conversations/Bank/Caldarus/Relationship Lines/Marriage, Conversations/Bank/Caldarus/Relationship Lines/Relationship… |
| 7 | `bul_dialogue_bank_caldarus_03.meta.toml` | 514 | 25,687 | prose | Conversations/Bank/Caldarus/Date Lines, Conversations/Bank/Caldarus/Gift Lines… |
| 8 | `bul_dialogue_bank_celine.meta.toml` | 483 | 21,046 | prose | Conversations/Bank/Celine/Banked Lines, Conversations/Bank/Celine/Relationship Lines |
| 9 | `bul_dialogue_bank_hayden_01.meta.toml` | 569 | 29,077 | prose | Conversations/Bank/Hayden/Relationship Lines |
| 10 | `bul_dialogue_bank_hayden_02.meta.toml` | 462 | 25,722 | prose | Conversations/Bank/Hayden/Banked Lines, Conversations/Bank/Hayden/Date Lines… |
| 11 | `bul_dialogue_bank_march_01.meta.toml` | 682 | 32,145 | prose | Conversations/Bank/March/Relationship Lines |
| 12 | `bul_dialogue_bank_march_02.meta.toml` | 574 | 24,507 | prose | Conversations/Bank/March/Banked Lines, Conversations/Bank/March/Date Lines… |
| 13 | `bul_dialogue_bank_minor_npcs_01.meta.toml` | 535 | 32,657 | prose | Conversations/Bank/Nora/Banked Lines, Conversations/Bank/Nora/Gift Lines… |
| 14 | `bul_dialogue_bank_minor_npcs_02.meta.toml` | 501 | 30,727 | prose | Conversations/Bank/Maple/Banked Lines, Conversations/Bank/Maple/Gift Lines… |
| 15 | `bul_dialogue_bank_minor_npcs_03.meta.toml` | 438 | 28,270 | prose | Conversations/Bank/Terithia/Banked Lines, Conversations/Bank/Terithia/Gift Lines… |
| 16 | `bul_dialogue_bank_minor_npcs_04.meta.toml` | 359 | 24,172 | prose | Conversations/Bank/Luc/Banked Lines, Conversations/Bank/Luc/Gift Lines… |
| 17 | `bul_dialogue_bank_minor_npcs_05.meta.toml` | 286 | 15,644 | prompts+prose | Conversations/Bank/Merri/Banked Lines, Conversations/Bank/Merri/Gift Lines… |
| 18 | `bul_dialogue_bank_olric.meta.toml` | 286 | 18,651 | prose | Conversations/Bank/Olric/Banked Lines, Conversations/Bank/Olric/Gift Lines… |
| 19 | `bul_dialogue_bank_reina_01.meta.toml` | 646 | 32,706 | prose | Conversations/Bank/Reina/Relationship Lines |
| 20 | `bul_dialogue_bank_reina_02.meta.toml` | 459 | 24,760 | prose | Conversations/Bank/Reina/Banked Lines, Conversations/Bank/Reina/Date Lines… |
| 21 | `bul_dialogue_bank_ryis_01.meta.toml` | 592 | 34,483 | prose | Conversations/Bank/Ryis/Relationship Lines/Child, Conversations/Bank/Ryis/Relationship Lines/Marriage… |
| 22 | `bul_dialogue_bank_ryis_02.meta.toml` | 492 | 26,340 | prose | Conversations/Bank/Ryis/Banked Lines, Conversations/Bank/Ryis/Date Lines… |
| 23 | `bul_dialogue_bank_seridia_01.meta.toml` | 619 | 31,440 | prompts+prose | Conversations/Bank/Seridia/Banked Lines, Conversations/Bank/Seridia/Date Lines… |
| 24 | `bul_dialogue_bank_seridia_02.meta.toml` | 469 | 27,107 | prose | Conversations/Bank/Seridia/Relationship Lines/Child, Conversations/Bank/Seridia/Relationship Lines/Marriage |
| 25 | `bul_dialogue_bank_valen_01.meta.toml` | 488 | 29,285 | prose | Conversations/Bank/Valen/Relationship Lines/Child, Conversations/Bank/Valen/Relationship Lines/Marriage |
| 26 | `bul_dialogue_bank_valen_02.meta.toml` | 499 | 28,539 | prose | Conversations/Bank/Valen/Banked Lines, Conversations/Bank/Valen/Date Lines… |

## F — катсцени

| # | work файл | ключове | знака | вид | units |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `bul_cutscene_festival_events_shooting_star.meta.toml` | 473 | 21,560 | prompts+prose | Cutscenes/Festival Events/shooting_star/shooting_star_adeline, Cutscenes/Festival Events/shooting_star/shooting_star_balor… |
| 2 | `bul_cutscene_heart_events_children.meta.toml` | 850 | 32,112 | prose | Cutscenes/Heart Events/Children/Delivery, Cutscenes/Heart Events/Children/Dream |
| 3 | `bul_cutscene_heart_events_march.meta.toml` | 398 | 16,957 | prompts+prose | Cutscenes/Heart Events/March/march_eight_hearts, Cutscenes/Heart Events/March/march_four_hearts… |
| 4 | `bul_cutscene_heart_events_reina.meta.toml` | 314 | 16,760 | prompts+prose | Cutscenes/Heart Events/Reina/reina_eight_hearts, Cutscenes/Heart Events/Reina/reina_four_hearts… |
| 5 | `bul_cutscene_heart_events_wedding.meta.toml` | 726 | 32,673 | prose | Cutscenes/Heart Events/Wedding/Custom Wedding Parts/wedding_adeline, Cutscenes/Heart Events/Wedding/Custom Wedding Parts/wedding_balor… |
| 6 | `bul_cutscene_mixed_01.meta.toml` | 731 | 34,979 | prompts+prose | Cutscenes/Heart Events/Hayden/hayden_eight_hearts, Cutscenes/Heart Events/Hayden/hayden_four_hearts… |
| 7 | `bul_cutscene_mixed_02.meta.toml` | 523 | 29,544 | prompts+prose | Cutscenes/Heart Events/Eiland/eiland_eight_hearts, Cutscenes/Heart Events/Eiland/eiland_four_hearts… |
| 8 | `bul_cutscene_mixed_03.meta.toml` | 523 | 28,519 | prompts+prose | Cutscenes/Heart Events/Balor/balor_eight_hearts, Cutscenes/Heart Events/Balor/balor_four_hearts… |
| 9 | `bul_cutscene_mixed_04.meta.toml` | 544 | 26,827 | prompts+prose | Cutscenes/Heart Events/Celine/celine_eight_hearts, Cutscenes/Heart Events/Celine/celine_four_hearts… |
| 10 | `bul_cutscene_mixed_05.meta.toml` | 488 | 25,928 | prompts+prose | Cutscenes/Heart Events/Ryis/ryis_eight_hearts, Cutscenes/Heart Events/Ryis/ryis_four_hearts… |
| 11 | `bul_cutscene_mixed_06.meta.toml` | 376 | 16,846 | prompts+prose | Cutscenes/Heart Events/Seridia/seridia_eight_hearts, Cutscenes/Heart Events/Seridia/seridia_ten_hearts… |
| 12 | `bul_cutscene_story_events_mines.meta.toml` | 451 | 17,772 | prompts+prose | Cutscenes/Story Events/Mines/caldarus_recovery, Cutscenes/Story Events/Mines/dragon_tablet_pt_2… |
| 13 | `bul_cutscene_story_events_town_repair.meta.toml` | 629 | 33,496 | prompts+prose | Cutscenes/Story Events/Town Repair/apiaries_and_terrariums, Cutscenes/Story Events/Town Repair/lost_and_found… |


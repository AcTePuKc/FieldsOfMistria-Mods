# Character voice note backlog

`character_voices.md` currently covers the NPCs whose dialogue was translated
first — Eiland, Errol, Elsie, Hemlock, Josephine, and Juniper — plus March,
Adeline, Valen, Caldarus, Reina, and Ryis, whose notes were derived from
`tools/export_npc_voice_samples.py` output.

Wave E of `docs/bg-translation-batch-plan.json` translates 12,882 keys across 28
NPCs, so 19 of them still reach a translator without voice guidance: Balor,
Celine, Darcy, Dell, Dozy, Hayden, Henrietta, Holt, Landen, Louis, Luc, Maple,
Merri, Nora, Olric, Seridia, Stillwell, Taliferro, Terithia, Vera, Wheedle, and
Zorel.

The bundle no longer leaves this silent. When a batch involves a character
without notes, `tools/bg_batch.py export` writes a **Character voice notes are
not written yet** section naming them and telling the translator to derive the
register from the batch's own lines, the character's translated lines elsewhere,
and the official translations, keeping the characters distinct.

## Plan

1. `tools/export_npc_voice_samples.py` writes one sheet per NPC to
   `.archive/voice-samples/<npc>.md`: the NPC's own English lines sampled across
   every dialogue category, next to the shipped Russian, French, and Spanish
   renderings of the same keys.
2. Dedicated agents turn those sheets into short voice notes in the existing
   format: register, formality with the player, verbal habits, what the NPC
   talks about, and how they change as the relationship deepens. The notes must
   be derived from the sampled lines and the project glossary, not invented.
3. The conductor reviews the notes for contradictions with the existing six and
   appends them to `character_voices.md`.
4. Re-export any wave E batch bundle after the notes land, so the translators
   receive them.

The official translations in the sample sheets are a register reference only.
They are not a source of meaning, and their wording must not be copied.

## Why this matters

The voice notes are what keep a long dialogue bank consistent across several
translated files. Juniper's review pass, for example, relied on the existing
notes to keep her dry humour and her use of `Джуни`. Without equivalent notes,
each wave E batch would invent its own register for the same character.

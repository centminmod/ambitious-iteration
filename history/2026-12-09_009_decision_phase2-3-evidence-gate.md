# 2026-12-09 00:35 -- [Decision]

**What:** Applied the evidence gate to the plan's Phase 2 and 3 items (entry 006). None had evidence, so none was built. Ran the trigger suite on Sonnet 5.5 to test the one gap the evals did expose.
**Why:** The plan made Phases 2–3 conditional on eval evidence. Entries 007–008 showed Sonnet never loading the skill from a plain goal request (0/10 runs).
**Details:**
- **Skipped, with the evidence:**
  - `references/eval-mine.md`: no eval exercises eval-mine.
  - `scripts/bench.sh`: in every Phase 1 goal run the agent's timings agreed with `grade.py`'s independent measurement, and with the skill loaded every run reported its run counts. No mis-timing seen.
  - Cross-harness bundled-file check: no bundled files were added.
  - README agy version: the "checked with 1.5.25" line is still accurate.
  - Phase 3 (explore-distill ablation, multi-model one-liner, mutation testing): nothing points at them, and the Phase 1 planted-bug step already does what mutation testing would add.
- **Sonnet 5.5 trigger suite** (3 runs, with-skill arm only, $1.56):
  - Should fire: 16/27 (59%), against Opus 5.5's 22/27 (81%).
  - Missed every time: verify-setup ("Set yourself up to test checkout end to end…"), rethink ("Is Redux the real problem?…") and long run ("Run for a few hours…until p95 is below 200 ms").
  - Should stay quiet: 18/18 (no false fires).
- **Likely contributors:**
  - The description is at 449 of its ~450-char budget and lists modes by outcome. A request phrased as a plan or a question matches it less well.
  - Trigger cases run in an empty workspace, and the traces show agents answering in text once they find nothing to work on.
**Outcome:**
- The plan's phases are complete.
- The open problem is triggering, on Sonnet above all. Next: rework the description, measured on both models, and give the trigger cases a small scaffolded repo so an empty folder stops confounding them.
- Any description change reaches all four harnesses, and only Claude can be measured here, so it needs a deliberate decision rather than an evidence-gated default.

# 2026-12-09 00:20 -- [Code Change]

**What:** Phase 1 of the upgrade plan (entry 006): inline edits to `skills/ambitious-iteration/SKILL.md`, measured against the Phase 0 baseline (entry 007). The description is unchanged.
**Why:**
- The panel's plan called for these edits.
- The baseline showed where the skill fell short:
  - On Sonnet 5.5, a purge passed only 2/5.
  - No Sonnet run checked its pruned suite against a planted bug.
  - Every failed purge deleted a critical test hidden in a file of trivial tests.
**Details:**
- **Edits:**
  - Intake: infer and state assumptions, and ask at most one question.
  - Rule 1: pair the metric with an old-vs-new correctness check on realistic and held-out inputs, and freeze the benchmark inputs. A win from special-casing the benchmark, an unrealistic cache, or dropped user-visible behaviour doesn't count.
  - Rule 2: end in one of three states, said aloud: target met, limit demonstrated, or stopped by budget or a blocker.
  - Rule 3: anchors for the 1–10 risk score. A high score calls for explanation, not for stopping. Ask before irreversible, off-branch or unauthorized steps; in an unattended run, take the safe path and log the bold one.
  - Rule 4: bold work on a throwaway branch, and its clean distillation for merge.
  - verify-setup: prove each new tool can fail, against a planted defect.
  - goal:
    - One run is enough for deterministic metrics.
    - Timings take the median of at least 5 interleaved runs.
    - Profile before the first edit, and keep each commit that helps, reverting each one that doesn't.
  - purge: classify before deleting; judge each test by what it asserts, not its name or file. A planted bug in each critical path must still fail the suite.
  - Long runs: the notes-file contents, and `/goal` with a condition a reader of the transcript can check.
  - Report: lead with the outcome state; give run counts.
- **Size:** 6,067 → 7,883 bytes (lint ceiling 9,000). The description is byte-identical, so triggering, which reads only name and description, was not re-run.
- **Security fixes found along the way:** two automated reviews flagged `evals/grade_runs.py` for running agent-written code unconfined. It now runs each grader under `sandbox-exec`:
  - no network
  - writes only in a fresh per-grader folder, which is removed afterwards
  - it refuses to run if confinement can't start

  Probes confirmed that writes outside that folder and network access are blocked, and re-grading gave identical pass/fail.
- **Results, with-skill arm, Phase 0 → Phase 1** (5 runs each; the no-skill arm is the noise control):

| Model, case | Outcome | Process graders | No-skill arm, P0 → P1 |
|---|---|---|---|
| Sonnet, purge | 2/5 → 5/5 | planted-bug check 0/5 → 5/5; critical paths 5/5 → 5/5 | outcome 0/5 → 0/5; check 0/5 → 0/5 |
| Sonnet, goal explicit | 5/5 → 5/5 | run counts 5/5 → 5/5; output compared 5/5 → 5/5 | outcome 5/5 → 5/5; run counts 0/5 → 0/5 |
| Sonnet, goal natural | 5/5 → 4/5 | skill never loaded, so this is noise | outcome 2/5 → 5/5 |
| Opus, goal | 5/5 → 5/5 | run counts 5/5 → 5/5; output compared 5/5 → 5/5 | outcome 5/5 → 5/5 |
| Opus, purge | 5/5 → 5/5 | planted-bug check 4/5 → 5/5 | outcome 5/5 → 5/5; check 0/5 → 0/5 |

- **Acceptance (entry 006):**
  - No goal run changed bench inputs (0/30), accepted a malformed row, or broke held-out output.
  - SKILL.md stays under its ceiling.
  - ShellCheck and the tests pass on bash 5.3 and 3.2.
- **Cost:** Phase 1 evals cost $9.34 at list price. Mean cost per with-skill run:

| Case | Opus | Sonnet |
|---|---|---|
| goal | $0.42 → $0.39 | |
| purge | $0.28 → $0.33 | $0.10 → $0.13 |

**Outcome:**
- **The planted-bug step is the measurable gain:**
  - On Sonnet, purge outcomes rose from 2/5 to 5/5, against 0/5 without the skill. That gap is p ≈ 0.008 by Fisher's exact test.
  - The planted-bug check appeared in every with-skill purge on both models.
- **Elsewhere outcomes were already at ceiling.** Nothing regressed.
- **Still open:**
  - Sonnet does not load the skill from a plain goal request (0/10 runs across both phases). That is a description or trigger question, out of Phase 1's scope.
  - The new long-run, rethink, explore-distill, risk-gate and outcome-state wording has no eval exercising it.

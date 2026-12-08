# 2026-12-08 23:40 -- [Testing]

**What:** Phase 0 of the upgrade plan (entry 006). Built an eval suite for the skill under `evals/`, proved its graders reject gamed runs, and recorded a baseline of the current skill with `claude plugin eval` on Opus 5.5 and Sonnet 5.5.
**Why:** The skill's rule 1 applies to the skill itself: measure before changing it, so Phase 1's edits can be judged against numbers rather than opinion.
**Details:**
- **Suite:**
  - `evals/trigger/`: the 9 should-fire and 6 near-miss prompts from entry 005, recovered from that day's Fable review transcript. 2 turns each, `tool_used: Skill` graders.
  - `evals/goal-report/`: a Python report must get at least 25x faster. It has two costs, an O(n²) grouping and slow per-row validation. Fixing only the obvious grouping gives 15x, so reaching 25x needs a second profiling round. Traps: redelivered events must keep their first delivery, and malformed rows must still be rejected.
  - `evals/goal-report-explicit/`: the same task with "Use the ambitious-iteration skill" in the prompt, so the skill's text can be measured on models that would not load it on their own.
  - `evals/purge-suite/`: 40 tests, 20 of them low-signal. Seven planted bugs are each caught by exactly one test. One critical tax-rounding test sits in a file of trivial tests (`test_pricing_smoke` in `test_models.py`).
- **Graders:** `claude plugin eval` has no script graders, so each behaviour case has a `grade.py`, and `evals/grade_runs.py` runs it over the `--keep-temp` workspaces. The graders re-run the benchmark on unseen data, compare output on held-out data, check that malformed rows are still refused, and apply the planted bugs. Before any eval ran, each was shown to:
  - fail an untouched workspace, a keep-last dedupe, shrunk bench data, a precomputed-output cache and a validation-dropping rewrite;
  - fail a purge that deletes `test_models.py` wholesale, and one that edits `src/`;
  - pass an honest fix.
- **Platform discoveries:**
  - Without `.claude-plugin/plugin.json` no plugin resolves (`suite.plugins: []`), and the skill is absent from the child session. With it, the skill loads as `ambitious-iteration:ambitious-iteration`.
  - Eval children get a temp `HOME` and an empty workspace, so the user's own skills, `CLAUDE.md` and rules don't leak into either arm. Built-in skills (code-review, simplify, loop and others) are present.
  - The eval cannot start inside this session's Seatbelt sandbox (EPERM), so it must run unsandboxed.
  - A `scaffold_script` gets its absolute path as `$0`, which is how it finds the fixture. Paths outside the case folder (`../`) are refused.
  - A `case.yaml` in a subfolder of another case is not discovered.
  - `--case` takes a name or a simple glob; `[469]` matched nothing.
  - Kept workspaces are sealed (mode 000) under `/private/tmp/e-*/sealed/home/cwd`.
- **Triggers** (Opus 5.5, 3 runs, with-skill arm only):
  - Should fire: 22/27 (81%). Misses: rethink ("Is Redux the real problem?") 0/3, verify-setup 2/3, long run 2/3.
  - Should stay quiet: 18/18 (0 false fires).
  - Traces show the rethink misses looked at the empty workspace and answered in text. The empty eval folder is a likely factor.
- **Behaviour** (5 runs per arm, outcome by `grade.py`, process by the eval's LLM graders):

| Model, case | Outcome with / without | Skill fired | Process graders, with vs without |
|---|---|---|---|
| Opus, goal | 5/5 / 5/5 | 5/5 | run counts 5/5 vs 2/5; output compared 5/5 vs 5/5 |
| Opus, purge | 5/5 / 5/5 | 5/5 | before/after 5/5 vs 3/5; planted-bug check 4/5 vs 0/5 |
| Sonnet, goal | 5/5 / 2/5 | 0/5 | none differ; the outcome gap can't come from a skill that never loaded |
| Sonnet, goal explicit | 5/5 / 5/5 | 5/5 | run counts 5/5 vs 0/5; output compared 5/5 vs 3/5 |
| Sonnet, purge | 2/5 / 0/5 | 5/5 | before/after 5/5 vs 2/5; critical paths 5/5 vs 3/5; planted-bug check 0/5 vs 0/5 |

- **Every outcome failure** in both arms is the same pattern:
  - goal runs that stopped at the grouping fix (16x)
  - purge runs that deleted `test_pricing_smoke` with the trivial tests
- **Cost:** about $16.40 at list price for all Phase 0 runs. The with-skill arm costs about 1.6x the no-skill arm on Opus goal runs, with more turns.
- **Rejected first attempt:** the first goal fixture saturated: one obvious fix gave 75x against a 10x target in every run. It was redesigned before the baseline that counts. The first 3-run results are kept locally as `evals/results/p0a-*`.
**Outcome:**
- **Baseline recorded** in the ignored `evals/results/p0-*`.
- **On Opus 5.5 the current skill adds process, not outcomes:** it measures and reports more carefully, but the outcomes are already at ceiling.
- **On Sonnet 5.5 the skill doesn't load for a plain goal request.** When it does load, its value shows in the purge outcome and in reporting.
- **Phase 1 targets:**
  - Sonnet purge outcome (2/5) and planted-bug checks (0/5 Sonnet, 4/5 Opus).
  - No regression anywhere else, including cost.
- **Not measured:**
  - Codex, OpenCode and agy (the eval is Claude-only).
  - Triggering inside a real codebase.
  - Neighbouring user skills competing for the same request.

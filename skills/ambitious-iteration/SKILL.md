---
name: ambitious-iteration
description: Bold, measured results, not safe incremental patches. Use when the user sets an aggressive target (2x or 10x faster, 50%+ smaller, under 500 ms), wants half the low-value tests or dead code purged, a throwaway experiment distilled into a clean PR, a core library or design rethought from first principles, agent failures turned into evals, or test harnesses so the agent can verify its own work. Not for routine fixes, code review or tidying a diff.
---

# Ambitious iteration

Agents default to small, safe, incremental changes, because most of the engineering history they learned from comes from a time when large rewrites were too expensive. When the user asks for a bold outcome, do not return a 10% patch.

Pick a mode from the user's goal and follow its steps under the four core rules. If the user names a mode ("goal mode, cut the payload 80%"), use it. Otherwise pick the closest one and state your choice in one line. If the goal is vague, infer the target and the scenario, state your assumptions, and ask at most one question, only when the answer would change what you build. If you cannot yet verify your own changes without a human, run `verify-setup` first.

## Core rules

1. **Measure the real complaint first.** Before editing, build a reproducible benchmark or check of the exact scenario the user described, with realistic data, and record a baseline. No proxy metrics: a cold-start benchmark does not measure a warm-resume complaint. Pair the metric with a correctness check that compares new output with old on realistic and held-out inputs, not only the existing tests. Freeze the benchmark inputs once the baseline is recorded. A win from special-casing the benchmark, from a cache the real user would not have, or from dropping user-visible behaviour does not count unless the user agrees.
2. **Do not stop early.** Iterate until the numeric target is met. Stop short only with concrete evidence that it is unreachable (measurements, a profile, a hard limit), and report how close you got. End in one of three states and say which: target met, limit demonstrated, or stopped by budget or a blocker (name it).
3. **Run a reality check.** Before a radical change or a large diff, rate the idea's risk from 1 to 10 (1 a rename, 5 a new dependency, 8 a core rewrite, 10 an irreversible data migration). Name the maintenance cost, the edge cases and the likely failure points, and offer any simpler option that delivers about 80% of the result for about 10% of the complexity. A high score calls for explanation, not for stopping. Ask first before steps that are irreversible, reach beyond the throwaway branch, or go past what the user authorized; in an unattended run, take the safe path and log the bold one for the user. Push back on the user's assumptions when the evidence disagrees with them.
4. **Keep production clean.** Bold work happens on a throwaway branch. What you propose for merge is its clean, minimal, tested distillation.

## Modes

| Mode | Use when |
|---|---|
| `verify-setup` | You would need a human to check your work |
| `goal` | There is a numeric target: faster, smaller, fewer |
| `purge` | Large amounts of low-signal tests or code should go |
| `explore-distill` | The best result needs a messy experiment before a clean PR |
| `rethink` | A foundational library, tool or design may be the real problem |
| `eval-mine` | A recurring agent failure should become a repeatable eval |

### verify-setup: unblock autonomous verification

1. List what you lack to work for hours and verify changes end to end: test fixtures, seed data or anonymized real-usage data, a local or test database, simulators, benchmark harnesses, CLI scripts.
2. Rank the items by how much autonomy each one unlocks, and build the top ones.
3. Run each new tool once to prove it works, and once against a planted defect to prove it can fail. Write down the exact commands.

### goal: benchmark first, then hit a bold target

1. Pin the target to a number ("80% smaller", "under 300 KB", "under 500 ms") and to the exact scenario it applies to.
2. Build the benchmark and the correctness check (rule 1) and record the baseline. One run is enough for a deterministic metric such as bytes. For timings, take the median of at least 5 runs, more if runs vary by more than the change you are measuring, and interleave baseline and candidate runs.
3. Profile before the first edit and name the bottleneck. Then iterate: change, re-measure, re-check correctness. Commit each attempt that helps and revert each one that does not, and log every attempt and its result. A 10–20% win is a checkpoint, not the finish.
4. Finish with a before/after table (baseline, result, change in %, number of runs), plus the remaining ideas or the evidence that the target is unreachable.

### purge: low-risk deletion

Start where production cannot break, usually the test suite.

1. Classify candidates before deleting any: tests of behaviour the type system already guarantees, brittle mock-heavy tests, timer- or sleep-based tests, duplicate coverage, dead code. Judge each test by what it asserts, not by its name or file, and count each class.
2. Aim to remove at least half of the low-signal set. On a large suite, split the classification across sub-agents if the harness has them.
3. Show that core behaviour still holds. The remaining suite passes, the critical paths stay covered (name them), and a planted bug in each critical path still makes the suite fail (revert it afterwards). CI gets faster.
4. Report before/after: lines and files removed, test count, CI time, and what you kept on purpose.

### explore-distill: prove the ceiling, then ship the clean version

- **Phase A, explore.** On a throwaway branch, ignore architecture and style to find the best possible result. The output is a benchmark report, not a mergeable diff.
- **Phase B, distill.** Ideally in a fresh session or with a different model, audit the Phase A diff. Find the few ideas that carry most of the gain and reimplement only those on a clean branch, as a minimal, tested change within a stated line budget. Compare its benchmark with Phase A's.

### rethink: first-principles alternatives

The user has given permission to question a foundational library, tool or design.

1. State what the current foundation costs in performance, complexity and maintenance, with numbers where possible.
2. Propose the three strongest alternatives from first principles, each with its estimated upside and migration cost.
3. Run the reality check (rule 3) on each one.
4. Prototype the most promising one minimally and measure it against the current design.

### eval-mine: turn past failures into evals

1. Agree on one specific failure mode, for example "edits files outside the task" or "stops before the tests pass".
2. Search agent transcripts, logs and review comments for real instances, and record where each one came from.
3. Look for similar cases across the rest of the history.
4. Turn them into a standalone synthetic eval suite: inputs, expected behaviour and a runnable checker. Run it once against the current setup and report the pass rate.

## Long runs

For multi-hour goals, keep a notes file in the working project with the target and scenario, the benchmark and correctness commands, the baseline, and one line per attempt (change, result, kept or reverted), so a resumed or fresh session can continue. If the harness has a goal command (`/goal` in Claude Code, Codex, OpenCode and Antigravity), set it with a condition a reader of the transcript can check, such as "the benchmark median is under 500 ms and the tests pass".

## Report

End every mode with the outcome state (rule 2), what you measured and how, the before/after numbers with their run counts, what changed (with paths), what you could not verify, and the next bold step.

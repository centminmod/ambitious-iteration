---
name: ambitious-iteration
description: Push past safe 10% patches toward bold, measured results. Use when the user sets an aggressive target (2x or 10x faster, 50%+ smaller or fewer, delete half the tests or code), wants a long autonomous loop toward a numeric goal, wants to explore a big change and then distill it into a clean PR, wants a first-principles rethink with a reality check, or wants agent failures turned into evals. Modes are verify-setup, goal, purge, explore-distill, rethink and eval-mine.
---

# Ambitious iteration

Agents default to small, safe, incremental changes, because most of the engineering history they learned from comes from a time when large rewrites were too expensive. When the user asks for a bold outcome, do not return a 10% patch.

Pick a mode from the user's goal and follow its steps under the four core rules. If the user names a mode ("goal mode, cut the payload 80%"), use it. Otherwise pick the closest one and state your choice in one line. If you cannot yet verify your own changes without a human, run `verify-setup` first.

## Core rules

1. **Measure the real complaint first.** Before editing, build a reproducible benchmark or check of the exact scenario the user described, with realistic data, and record a baseline. No proxy metrics: a cold-start benchmark does not measure a warm-resume complaint.
2. **Do not stop early.** Iterate until the numeric target is met. Stop short only with concrete evidence that it is unreachable (measurements, a profile, a hard limit), and report how close you got.
3. **Run a reality check.** Before a radical change or a large diff, rate the idea's risk from 1 (routine) to 10 (reckless). Name the maintenance cost, the edge cases and the likely failure points, and offer any simpler option that delivers about 80% of the result for about 10% of the complexity. Push back on the user's assumptions when the evidence disagrees with them.
4. **Keep production clean.** Exploratory proof-of-concept work stays on a throwaway branch. Propose only clean, minimal, tested changes for merge.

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
3. Run each new tool once to prove it works, and write down the exact commands.

### goal: benchmark first, then hit a bold target

1. Pin the target to a number ("80% smaller", "under 300 KB", "under 500 ms") and to the exact scenario it applies to.
2. Build the benchmark (rule 1) and record the baseline. Run it several times to learn the noise.
3. Iterate: profile, change, re-measure. Log every attempt and its result. A 10–20% win is a checkpoint, not the finish.
4. Finish with a before/after table (baseline, result, change in %, number of runs), plus the remaining ideas or the evidence that the target is unreachable.

### purge: low-risk deletion

Start where production cannot break, usually the test suite.

1. Classify candidates: tests of behaviour the type system already guarantees, brittle mock-heavy tests, timer- or sleep-based tests, duplicate coverage, dead code.
2. Aim to remove at least half of the low-signal set. On a large suite, split the classification across sub-agents if the harness has them.
3. Show that core behaviour still holds. The remaining suite passes, the critical paths stay covered (name them), and CI gets faster.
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

For multi-hour goals, keep the target, the benchmark command and a progress log in a notes file, so a resumed or fresh session can continue. If the harness has a persistent goal loop, use it, with the numeric target as the exit condition.

## Report

End every mode with what you measured and how, the before/after numbers, what changed (with paths), what you could not verify, and the next bold step.

# 2026-12-08 21:40 -- [Discovery]

**What:** A three-vendor consult panel (Codex gpt-6.2-astra, Gemini 4 Neon via `agy`, Claude Opus 5.5) critiqued 12 upgrade ideas for the skill and proposed a phased plan. It also found three platform facts that change that plan.
**Why:** The user asked to make the skill more useful. The skill's own rule 1 says to measure before changing anything, and several brainstorm ideas rested on unchecked harness claims.
**Details:**
- **Discoveries,** confirmed by running the installed binaries:
  - **All four harnesses ship a native `/goal`.** Claude Code has `/goal`; its `/loop` is an interval scheduler, not a goal loop. Codex 0.174.0: `codex features list` prints `goals stable true`. OpenCode 2.4.3: the binary holds `Usage: /goal <objective> | pause | resume | clear`. `agy` also has one. A custom Stop-hook "goal gate" would be redundant.
  - **Claude Code 2.1.337 ships `claude plugin eval`.** It runs a with-skill and a without-skill arm and reports the delta. It has `tool_used: Skill` graders, scaffold scripts for fixture repos, `--runs`, `--max-cost-usd`, `--keep-temp` and `--no-publish`.
  - **The trigger prompts from entry 005 survive.** The 9 should-fire and 6 near-miss prompts are not in the repo, but they are in the 2026-12-07 Fable review transcript, so they can be recovered.
  - **`agy` is now 1.5.26.**
- **Refuted:** Gemini's claims that OpenCode has no built-in `/goal` and that Codex's is experimental.
- **Transcript locations,** checked on disk by the panel, for `eval-mine`:
  - Claude Code: `~/.claude/projects/<cwd>/<session>.jsonl`, plus `<session>/subagents/`.
  - Codex: `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`. Archived sessions are `.zst`, and the format is migrating.
  - OpenCode: SQLite at `~/.local/share/opencode/opencode.db`; read it through `opencode session export`.
  - `agy` CLI: `~/.gemini/antigravity-cli/brain/<id>/.system_generated/logs/transcript.jsonl`.
- **Installer:** it already ships subfolders. A scratch install kept `scripts/` and `references/` byte-identical and kept the exec bit. The tests still compare only `SKILL.md`.
- **Proposed plan (not yet approved).** Phase 0, measure:
  - Recover the 9+6 trigger prompts into a repo-root `evals/`. It must never sit inside `skills/`, because `install.sh` copies that whole folder to every user.
  - Build two fixtures. Goal: an O(n²) function with held-out inputs and a reachable 10x target. Purge: a test suite with seeded defects.
  - Write a grader that recomputes results itself.
  - Run `claude plugin eval` against the current skill to record a baseline.
- **Phase 1, inline edits to `SKILL.md`, description unchanged:**
  - A correctness guard and frozen benchmark inputs, under rule 1.
  - Outcome states, under rule 2: target met, demonstrated limit, or incomplete at budget.
  - A risk gate on irreversible or unauthorized steps rather than on a raw score, plus anchors for the scale, under rule 3.
  - Noise defaults tied to the measured noise, with one run for deterministic metrics.
  - Profile before the first edit, and revert failed attempts.
  - A seeded-defect check in `verify-setup` and `purge`.
  - Intake: infer and state assumptions, and ask at most one question.
  - Name `/goal` and add an inline notes skeleton to "Long runs".
  - A lint test for the description limits, a size ceiling, and a whole-tree diff.
- **Phase 2, only with evidence:** `references/eval-mine.md`; a measurement-only `scripts/bench.sh`, if evals show agents mis-timing; a check that the other harnesses read bundled files from a global install.
- **Phase 3, only with evidence:** ablation for `explore-distill`, a one-line multi-model note, and optional mutation testing.
- **Cut:**
  - the "amplify" mode, because the description is at 449 of its ~450-char budget and a timid request can't match a bold-target description
  - the custom Stop hook
  - a report template
  - six per-mode reference files
**Outcome:** No skill or installer change yet. The full report, findings and scorecard are local only (gitignored) in `tmp/consult-reports/run-2026-12-08-101500-k4p9*`. Citations: 64 of 65 verified, with 1 truncated quote whose lines still back its claim. Still untested:
- whether `claude plugin eval` finds the skill without a `plugin.json`
- whether eval runs in this repo pick up its `CLAUDE.md`
- whether Codex and `agy` sandboxes let an agent read bundled files from a global install
- OpenCode at runtime

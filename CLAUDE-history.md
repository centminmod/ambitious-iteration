# Development History: ambitious-iteration

> Index of development entries for this project. Each entry is a separate file in `history/`. This file is the lightweight reference -- read individual entries on demand for full details.

## How This Works

- This file is an **index only** -- one line per entry with a link to the full entry file
- Full entry content lives in `history/YYYY-MM-DD_NNN_category_slug.md`
- The counter at `history/.counter` tracks the next sequence number
- Claude should update this index whenever a new entry is created

---

## Phase 0: Planning

| # | Date | Category | Summary | File |
|---|------|----------|---------|------|
| 001 | 2026-12-06 | configuration | Set up CLAUDE.md, core rules, development history, and private source notes | [history/2026-12-06_001_configuration_claude-code-setup.md](history/2026-12-06_001_configuration_claude-code-setup.md) |
| 002 | 2026-12-06 | discovery | Verified skill discovery paths for Claude Code, Codex, OpenCode, Antigravity | [history/2026-12-06_002_discovery_harness-skill-paths.md](history/2026-12-06_002_discovery_harness-skill-paths.md) |
| 003 | 2026-12-06 | discovery | Consult panel corrected skill paths: agy reads ~/.agents/skills, Codex dedupes links, precedence rules | [history/2026-12-06_003_discovery_panel-verified-skill-paths.md](history/2026-12-06_003_discovery_panel-verified-skill-paths.md) |

---

## Phase 1: Implementation

| # | Date | Category | Summary | File |
|---|------|----------|---------|------|
| 004 | 2026-12-06 | code-change | Built the skill, installer, tests and README; found agy skips symlinked workspace skill folders | [history/2026-12-06_004_code-change_skill-and-installer.md](history/2026-12-06_004_code-change_skill-and-installer.md) |
| 005 | 2026-12-07 | code-change | Rewrote the skill description for plain-language triggers per mode and a "Not for" clause (449 chars) | [history/2026-12-07_005_code-change_skill-description-triggers.md](history/2026-12-07_005_code-change_skill-description-triggers.md) |

---

## Phase 2: Skill Upgrade

| # | Date | Category | Summary | File |
|---|------|----------|---------|------|
| 006 | 2026-12-08 | discovery | Consult panel planned the skill upgrade; found native `/goal` in all four harnesses, `claude plugin eval`, and recoverable trigger prompts | [history/2026-12-08_006_discovery_panel-upgrade-plan.md](history/2026-12-08_006_discovery_panel-upgrade-plan.md) |
| 007 | 2026-12-08 | testing | Phase 0: eval suite with gaming-proof graders; baseline on Opus 5.5 and Sonnet 5.5 (skill adds process on Opus, outcome only where it loads on Sonnet) | [history/2026-12-08_007_testing_phase0-eval-baseline.md](history/2026-12-08_007_testing_phase0-eval-baseline.md) |
| 008 | 2026-12-09 | code-change | Phase 1: SKILL.md edits (correctness guard, outcome states, risk gate, planted-bug checks, run counts); Sonnet purge 2/5 → 5/5, no regressions; grading sandboxed | [history/2026-12-09_008_code-change_phase1-skill-edits.md](history/2026-12-09_008_code-change_phase1-skill-edits.md) |
| 009 | 2026-12-09 | decision | Phases 2–3 skipped for lack of evidence; Sonnet 5.5 triggers 16/27 vs Opus 22/27, so the next gap is the description | [history/2026-12-09_009_decision_phase2-3-evidence-gate.md](history/2026-12-09_009_decision_phase2-3-evidence-gate.md) |
| 010 | 2026-12-09 | decision | Description rework rejected: 8 candidates overfit or tied on held-out prompts; trigger suite now runs in an app repo with two held-out sets (Opus 84%, Sonnet 43%) | [history/2026-12-09_010_decision_description-rework-rejected.md](history/2026-12-09_010_decision_description-rework-rejected.md) |

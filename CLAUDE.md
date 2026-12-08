# CLAUDE.md

<!-- Project-specific context only. Behavioral rules: .claude/rules/core-rules.md -->
<!-- Run /init to auto-populate (or CLAUDE_CODE_NEW_INIT=1 for interactive mode) -->
<!-- Keep under 200 lines. If removing a line wouldn't cause mistakes, cut it -->

## Project Overview

- Name: ambitious-iteration
- Description: Builds the `ambitious-iteration` Agent Skill (from ideas in a YouTube video and a Gemini session) and an installer that sets it up for Claude Code, Codex, OpenCode, and Antigravity
- Source notes: `private/gemini-session-notes.md` (gitignored, local only; never cite the temporary share URL in tracked files)
- Stack: Bash (installer, tests), Markdown (skill), Python 3.9+ stdlib (eval fixtures and graders). Entry: `install.sh`

## Build, Test & Verify

- Lint: `shellcheck install.sh tests/test-install.sh evals/*/scaffold.sh evals/trigger/repo.sh evals/trigger/*/scaffold.sh`
- Test: `bash tests/test-install.sh` and `/bin/bash tests/test-install.sh` (bash 3.2). The tests use a throwaway `HOME` and Git repo and never touch real harness folders. They also lint the skill's description (≤450 chars, no `": "` or angle brackets) and cap SKILL.md at 9000 bytes.
- Evals: `claude plugin eval .` then `python3 evals/grade_runs.py` (commands in README "Evals"). They bill model usage and must run outside this session's sandbox. Never edit SKILL.md while an eval runs: it loads the skill live from this repo. To compare description candidates, run each from a temp copy (`.claude-plugin/`, `skills/`, `evals/trigger/`) holding its own SKILL.md; copies can run in parallel.

## Code Style

- Bash with `set -euo pipefail`, tab indents, compatible with bash 3.2 (no associative arrays, `mapfile` or `readlink -f`).
- Never end a function or script with `cond && cmd`: under `set -e` it fails when `cond` is false.

## Architecture

- `skills/ambitious-iteration/SKILL.md` is the single source of the skill. It sits outside `.agents/skills` and `.claude/skills`, so harnesses started in this repo don't load it as a project skill.
- `install.sh` copies that folder to `~/.agents/skills/` (global) or `<repo>/.agents/skills/` (`--local`), then links it for Claude Code and, for global installs, the Antigravity App and IDE. Path decisions and their evidence: history entries 002–004.
- Workspace `.agents/skills/<skill>` must be a real folder: the Antigravity CLI skips symlinked skill folders there.
- `evals/` lives at the repo root, never inside `skills/`: `install.sh` copies the whole skill folder to every user. `.claude-plugin/plugin.json` exists only so `claude plugin eval` can load the skill (without it no plugin resolves). Trigger cases share the app in `evals/trigger/repo/` through a `scaffold.sh` shim in each case folder, since a scaffold path may not leave its case folder. Eval decisions and baselines: history entries 006–007 and 010.

## Tools

Use `rg` not grep, `fd` not find.

## Rules Dependency

This template requires `.claude/rules/core-rules.md` for behavioral rules. If `.claude/rules/` is missing or empty, alert the user and direct them to https://github.com/centminmod/my-claude-code-setup to obtain the companion rules files.

---

## Memory System

This project uses a dual-memory architecture:

**Primary (git-shared):** CLAUDE-*.md files in repo root — read on demand:

| File | Read When |
|------|-----------|
| CLAUDE-activeContext.md | Session start (state and goals) |
| CLAUDE-patterns.md | Before implementing (code patterns) |
| CLAUDE-decisions.md | Before design choices (ADRs) |
| CLAUDE-troubleshooting.md | When debugging (known fixes) |
| CLAUDE-config-variables.md | When touching config |

**Shadow (machine-local):** Native auto memory mirrors key content for resilience:

| Auto Memory File | Mirrors | Purpose |
|-----------------|---------|---------|
| memory/MEMORY.md | Index of all memory bank files | Always loaded (200 lines) |
| memory/patterns.md | CLAUDE-patterns.md | Survives CLAUDE.md reset |
| memory/architecture.md | CLAUDE-decisions.md | Survives CLAUDE.md reset |
| memory/build.md | Build, Test & Verify section | Survives CLAUDE.md reset |

All optional — check existence first. Include CLAUDE.md, CLAUDE-*.md and the `.claude/` directory and its files in commits (`.claude/settings.local.json` stays machine-local).

<!-- BACKUP TIP: Create a private git repo for memory bank backups:
     rsync -av ./CLAUDE.md ./CLAUDE-*.md ./.claude/ ~/my-project-memory-backup/
     This keeps an extra private copy of the memory bank. -->

### Sync Workflow

After significant work: update CLAUDE-*.md files, then sync key content to auto memory topic files.

If CLAUDE.md is ever reset or wiped, auto memory retains project knowledge — check `/memory` to recover context.

---
## Development History Requirement

**MANDATORY:** This project maintains a living development history. Use progressive disclosure: a lightweight index file plus individual entry files.

### Structure

```text
CLAUDE-history.md              # Index only -- one row per entry, links to files
history/
  .counter                     # Plain text integer, next sequence number to use
  2026-04-10_001_decision_initial-architecture.md
  2026-04-10_002_code-change_add-auth-flow.md
  ...
```

### What Gets Logged (Meaningful State Transitions Only)

The history should capture narrative-worthy moments, not mechanical edits. Before creating an entry, ask: "Would this be useful context in a retrospective, handoff, or public write-up about building this project?" If the answer is no, skip it.

**LOG these (meaningful state transitions):**
- A feature or tool reaching working state
- An architectural or implementation decision
- A bug or problem encountered, investigated, and resolved
- A new dependency added and why it was chosen
- A deployment attempt (success or failure)
- An unexpected discovery about a platform, API, or library
- A significant refactor that changes structure or design
- A configuration change that affects behavior
- A documentation change that materially improves onboarding, operation, or implementation clarity
- Batched related small changes as a single entry when together they represent one meaningful milestone

**DO NOT LOG these (mechanical noise):**
- Fixing a typo, formatting, or linting
- Renaming a variable or file without changing behavior
- Adding or removing imports only
- Adjusting whitespace, comments, or style only
- Intermediate saves while a feature is still in progress
- Retrying a command that failed due to a transient issue
- Reading files or researching without a resulting action

**When in doubt:** Batch related small changes into one entry rather than logging each one separately.

### Procedure for Creating a New Entry

1. Read `history/.counter` to get the next sequence number (for example `10`)
2. Create a new file: `history/YYYY-MM-DD_NNN_category_slug.md` where:
   - `YYYY-MM-DD` is today's date
   - `NNN` is the counter value, zero-padded to 3 digits (for example `010`)
   - `category` is one of: `code-change`, `decision`, `bug-fix`, `dependency`, `deployment`, `refactor`, `configuration`, `testing`, `documentation`, `discovery`
   - `slug` is a short kebab-case description
3. Write the entry file using this format:

```markdown
# YYYY-MM-DD HH:MM -- [Category]

**What:** Brief description of what happened
**Why:** Rationale or trigger for this change
**Details:** Technical details, decisions made, or relevant implementation notes
**Outcome:** Result or current state after this change
```

4. Append a new row to the appropriate table in `CLAUDE-history.md`:

```markdown
| NNN | YYYY-MM-DD | Category | One-line summary | [history/filename.md](history/filename.md) |
```

5. Increment `history/.counter` (for example `10` becomes `11`)
6. At the same checkpoint, review the high-signal docs most likely to have drifted and update them if needed. Typical examples include:
   - `README.md`
   - architecture / ADR / implementation docs
   - operator or runbook docs
   - `CLAUDE.md` / `AGENTS.md`

### When to Create an Entry

Create an entry at these natural checkpoints:
- A feature or tool is complete and working
- A decision is made that shapes the direction of the project
- A bug is fully resolved
- A deployment is attempted
- A surprising discovery is confirmed
- Before a git commit that represents a logical unit of work

At those checkpoints, also ask: "Did this change make any planning, onboarding, implementation, or operator docs inaccurate?" If yes, update those docs in the same unit of work.

### Important

- **Do NOT dump full details into `CLAUDE-history.md`** -- it is an index only
- **Do NOT read every history entry file by default** -- read the index first, then load individual entries on demand
- **Do NOT skip the counter increment** -- it prevents filename collisions
- **Do NOT treat docs as automatically current** -- meaningful changes should trigger a drift review

---

## Context Layers

| Layer | Location | Loads | Shared | Resilient |
|-------|----------|-------|--------|-----------|
| Project context | This file | Always | Git | No |
| Core rules | `.claude/rules/core-rules.md` | Always | Git | Yes |
| Auto memory | memory/MEMORY.md | Always (200 lines) | No | Yes |
| Auto memory topics | memory/*.md | On demand | No | Yes |
| Path-scoped rules | `.claude/rules/*.md` | Matching files | Git | Yes |
| User rules | `~/.claude/rules/*.md` | Always | No | Yes |
| Skills | `.claude/skills/` | On demand | Git | Yes |
| Personal overrides | `CLAUDE.local.md` | Always | No | Local |
| Memory bank | CLAUDE-*.md | On demand | Git | No |

<!-- To share rules across projects: ln -s ~/shared-rules .claude/rules/shared -->

Use `/memory` to inspect loaded files. Root CLAUDE.md survives `/compact`.

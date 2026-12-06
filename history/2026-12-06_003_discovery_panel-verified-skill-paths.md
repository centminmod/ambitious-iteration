# 2026-12-06 18:06 -- [Discovery]

**What:** A three-vendor consult panel (Codex gpt-6.2-astra, Gemini 4 Neon via `agy`, Claude Opus 5.5) re-checked the harness skill paths from entry 002 against official docs, version-tagged source and the installed binaries. Its corrections are now in the local-only `private/gemini-session-notes.md`, section 5.
**Why:** Entry 002 rested on docs alone. A cross-vendor check with a claim-check round could test the behavioural claims (duplicates, symlinks, precedence) that docs leave open.
**Details:**
- **Correction:** the Antigravity CLI reads `~/.agents/skills` globally. The installed `agy` 1.5.25 binary carries the release note "Added discovery of user-global skills in `~/.agents/skills`", with `~/.gemini` skills winning name collisions. No `skills.json` registers it. The docs don't list this folder, so entry 002's "does not list `~/.agents/skills` globally" is true of the docs but not of the CLI. Whether the App and IDE read it is unknown.
- **Correction:** Codex dedupes by resolved `SKILL.md` path. Two links to one skill are listed once (0.174.0 release test, and a run on the installed binary). Only separate copies both appear, so entry 002's "both show up" holds for a global and a local copy, not for links.
- **Missing precedence rules, now recorded:**
  - Claude Code: personal beats project, so a global install hides a `--local` copy.
  - OpenCode: the whole `.claude` family registers before the whole `.agents` family, so a global `~/.agents/skills` skill beats a project `.claude/skills` skill with the same ID.
  - Antigravity: keeps one copy. Priority is a repo-configured personal folder, then workspace, then `~/.gemini/config/`; the CLI-only `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` outrank all of them.
- **Outside a Git repo,** Antigravity checks only the workspace folder, and Codex (source reading) only the CWD, which affects the installer's `--local` `pwd` fallback.
- **`skills.json`:** paths must be absolute (`~` is not expanded), wildcards are not supported, an entry may name one skill folder, and a merge must keep existing `entries`, `inherits` and `exclude`.
- **Resolved items from entry 002:** OpenCode 2.4.3 follows symlinked skill folders (source and tests) and documents an explicit trigger, `@skill-id`.
- **Refuted by the panel** (the original notes stand): OpenCode walks to the filesystem root, not just the worktree root. The Antigravity CLI-only folders outrank the workspace. A dangling skill link does not block Claude Code loading.
- **Detection:** check for `agy` plus `~/.gemini/config`, and the corrected warning covers both `~/.codex/skills` and `.codex/skills`. Entry 002's short forms omitted the second item in each.
**Outcome:** Install targets are unchanged and confirmed. Installer design changes: the `agy` CLI needs no global link; the App/IDE entry in `~/.gemini/config/skills/` stays until tested; warn on global+local Claude Code installs; handle `--local` outside a Git repo. Still untested: Antigravity runtime support for symlinked skill folders, App/IDE reading of `~/.agents/skills`, and Codex's CWD-only fallback. Panel citations: 74 of 75 verified (1 outside the project).

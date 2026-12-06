# 2026-12-06 17:08 -- [Configuration]

**What:** Set up Claude Code project scaffolding: `CLAUDE.md` (from CLAUDE-template-3), `.claude/rules/core-rules.md`, and the progressive-disclosure development history system (`CLAUDE-history.md` index, `history/` entries, `history/.counter`).
**Why:** Give Claude persistent project context, shared behavioral rules, and a running development log before work starts on the skills from the YouTube video and Gemini session.
**Details:**
- Sources (master branch of https://github.com/centminmod/my-claude-code-setup): `CLAUDE-template-3.md`, `CLAUDE-history-template.md`, `.claude/rules/core-rules.md` (copied verbatim).
- Deviation: the memory-bank commit rule was flipped from "Exclude CLAUDE.md and CLAUDE-*.md from commits" to include them and the `.claude/` directory. `.claude/settings.local.json` and `.claude/.cc-writes/` stay out of git through the global gitignore. The BACKUP TIP comment was reworded because its "excluded from the public repo" wording no longer applies.
- Deviation: dropped the template's "`tree` is not installed" line because `tree` is installed on this machine (`rg` and `fd` are also present).
- The Gemini session was captured as a skill and installer spec in `private/gemini-session-notes.md`. `private/` is gitignored because the share link is temporary and the notes are for local use only. Tracked files do not reference the share URL.
- The Development History block is pasted into `CLAUDE.md`. The index uses the phased layout (Phase 0: Planning, Phase 1: Implementation). No `AGENTS.md` is kept.
**Outcome:** Scaffolding is in place. There is no application code yet.

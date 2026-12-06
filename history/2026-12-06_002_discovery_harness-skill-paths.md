# 2026-12-06 17:17 -- [Discovery]

**What:** Checked where Claude Code, Codex, OpenCode, and Antigravity discover Agent Skills, using official docs and Context7, before building the `ambitious-iteration` installer.
**Why:** The installer design in the source Gemini session relied on paths Gemini had stated without checking, and some of them conflicted with each other.
**Details:**
- Claude Code reads `.claude/skills/` and `~/.claude/skills/`, not `.agents/skills`. Symlinked skill folders are officially supported, and a skill is loaded once even if several locations point at the same target.
- Codex reads `.agents/skills` (from CWD up to the repo root) and `~/.agents/skills`, plus `/etc/codex/skills`. It follows symlinks. It does not merge same-name skills; both show up.
- OpenCode v2 reads `.opencode/skills` and `~/.config/opencode/skills`. As compatibility sources it also reads `.claude/skills`, `.agents/skills`, `~/.claude/skills`, and `~/.agents/skills`. When IDs collide, the later-registered source wins.
- Antigravity reads workspace `.agents/skills/` (`.agent/` is a legacy name) and global `~/.gemini/config/skills/`. It does not list `~/.agents/skills` globally. The CLI binary is `agy`, not `antigravity`.
- Corrections to the source design: drop the `.agent/skills` link in `--local` mode, detect Antigravity via `agy`, and never link into `.codex/skills`. Claude Code needs a link in both modes. Antigravity needs one only for global installs; a `~/.gemini/config/skills.json` manifest is the documented alternative to a symlink.
- Installed versions checked: Claude Code 2.1.337, Codex CLI 0.174.0, OpenCode v2.4.3, `agy` 1.5.25.
- The full comparison table and source links are in the local-only `private/gemini-session-notes.md`, section 5.
**Outcome:** Install targets are grounded in docs. Still unverified: symlink handling in OpenCode and Antigravity, and an explicit `/skill` trigger in OpenCode. Test these when building the installer.

# 2026-12-06 19:14 -- [Code-change]

**What:** Built the `ambitious-iteration` skill (`skills/ambitious-iteration/SKILL.md`), the installer (`install.sh`), an installer test suite (`tests/test-install.sh`) and the README.
**Why:** First implementation of the skill and installer specified in the source notes and the verified skill paths from entries 002 and 003.
**Details:**
- **Skill:** four core rules (measure the real complaint, don't stop early, reality check, keep production clean) and six modes (`verify-setup`, `goal`, `purge`, `explore-distill`, `rethink`, `eval-mine`), each with steps. The description avoids `: ` so every harness's YAML parser accepts it. Codex caps `name` at 64 characters and requires a description; Claude Code truncates description text at 1,536 characters (Context7).
- **Single source:** the skill lives in `skills/`, not in the installer as a heredoc as Gemini proposed, so the two can't drift. It sits outside `.agents/skills`, so harnesses run in this repo don't load it.
- **Installer:**
  - Copies to `~/.agents/skills/` or `<repo>/.agents/skills/` (`--local`, from any subfolder).
  - Links into `${CLAUDE_CONFIG_DIR:-~/.claude}/skills/`. A `--local` install always gets the relative Claude Code link, because the repo is shared.
  - Links `~/.gemini/config/skills/` globally when that folder exists. Codex and OpenCode get no links.
  - `--uninstall` removes only its own links and copies. `--dry-run` changes nothing.
  - Warns when the other scope is also installed, and when `--local` runs outside Git.
  - Fixes Gemini's script: no trailing `cond && echo` exit-1 bug, and it never links over a real folder or replaces a copy that isn't this skill.
  - Bash 3.2 compatible.
- **Tests:** 36 checks against a throwaway `HOME` and Git repo. All pass under bash 5.3 and macOS `/bin/bash` 3.2. ShellCheck is clean.
- **Discovery, checked on the installed binaries in temporary repos:**
  - Claude Code 2.1.337 loads the skill through the relative `.claude/skills` link (startup event lists it as a skill and a slash command).
  - Codex 0.174.0 lists it once, both as a real folder and as a symlinked folder (`codex debug prompt-input`).
  - **Discovery:** the `agy` 1.5.25 CLI skips a symlinked skill folder in workspace `.agents/skills`, but lists a real copy at the same path. It does follow a symlinked skill folder in `~/.gemini/config/skills/` (temporary link, removed after the check). So the installer's global Antigravity link works, and workspace copies must be real folders.
  - OpenCode 2.4.3 was not checked at runtime. `opencode api … skill.list` returned an empty list, and the server reported "Skill not found" even for existing global skills, so that route doesn't show discovery.
**Outcome:** The skill and installer work, with tests. Nothing was installed globally on this machine. Still open: OpenCode at runtime, whether the Antigravity App and IDE follow the `~/.gemini/config/skills` link (only the CLI was checked), and Claude Code `/import`.

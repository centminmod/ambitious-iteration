#!/usr/bin/env bash
# Install, update or remove the ambitious-iteration Agent Skill for
# Claude Code, Codex, OpenCode and Antigravity. See ./install.sh --help.
# Keep this script compatible with bash 3.2 (macOS /bin/bash).
set -euo pipefail

SKILL=ambitious-iteration
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/skills/$SKILL"
CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

usage() {
	cat <<EOF
Usage: ./install.sh [--local] [--uninstall] [--dry-run]

Installs the $SKILL Agent Skill from this repo. Re-run to update it.

  (default)    Global install. Copies the skill to ~/.agents/skills/$SKILL,
               which Codex, OpenCode and the Antigravity CLI read. Links it
               into ~/.claude/skills (Claude Code) and ~/.gemini/config/skills
               (Antigravity App and IDE) when those are present.
  --local      Project install. Copies the skill to
               <repo root>/.agents/skills/$SKILL and adds the relative link
               .claude/skills/$SKILL for Claude Code. Commit both.
  --uninstall  Remove this installer's copy and links for the chosen scope.
  --dry-run    Show the changes without making them.
  -h, --help   Show this help.
EOF
}

scope=global action=install dry=0
for arg in "$@"; do
	case $arg in
	--local) scope=local ;;
	--uninstall) action=uninstall ;;
	--dry-run) dry=1 ;;
	-h | --help)
		usage
		exit 0
		;;
	*)
		printf 'Unknown option: %s\n\n' "$arg" >&2
		usage >&2
		exit 2
		;;
	esac
done

warn() { printf 'warning: %s\n' "$*" >&2; }
die() {
	printf 'error: %s\n' "$*" >&2
	exit 1
}
row() { printf '  %-12s %s\n' "$1" "$2"; }
run() { if [ "$dry" = 1 ]; then printf '  (dry run) %s\n' "$*"; else "$@"; fi; }
has() { command -v "$1" >/dev/null 2>&1; }
is_ours() { [ -f "$1/SKILL.md" ] && grep -q "^name: $SKILL\$" "$1/SKILL.md"; }
links_to() { [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]; } # links_to TARGET LINK

# link HARNESS TARGET LINK: point LINK at TARGET, unless a real folder is in the way.
link() {
	if links_to "$2" "$3"; then
		row "$1" "linked $3"
	elif [ -e "$3" ] && [ ! -L "$3" ]; then
		row "$1" "skipped, $3 is not a link"
		warn "$3 was left alone. Remove it and re-run to use the shared copy."
	else
		run mkdir -p "$(dirname "$3")"
		run ln -sfn "$2" "$3"
		row "$1" "linked $3"
	fi
}

# unlink_ours HARNESS TARGET LINK: remove LINK only if it points at TARGET.
unlink_ours() {
	if links_to "$2" "$3"; then
		run rm "$3"
		row "$1" "removed $3"
	elif [ -e "$3" ] || [ -L "$3" ]; then
		warn "$3 does not point at $2, so it was left alone."
	fi
}

if [ "$scope" = local ]; then
	if ! root=$(git rev-parse --show-toplevel 2>/dev/null); then
		root=$(pwd -P)
		warn "$root is not in a Git repo. Codex and Antigravity will find the skill only when started in this folder."
	fi
	dest="$root/.agents/skills/$SKILL"
	other="$HOME/.agents/skills/$SKILL"
	claude_link="$root/.claude/skills/$SKILL"
	claude_target="../../.agents/skills/$SKILL" # relative, so the committed link works in every clone
	where=".agents/skills"
else
	dest="$HOME/.agents/skills/$SKILL"
	other=""
	if root=$(git rev-parse --show-toplevel 2>/dev/null); then
		other="$root/.agents/skills/$SKILL"
	fi
	claude_link="$CLAUDE_HOME/skills/$SKILL"
	claude_target="$dest"
	ag_link="$HOME/.gemini/config/skills/$SKILL"
	# shellcheck disable=SC2088 # display text, not a path
	where="~/.agents/skills"
fi

if [ "$dry" = 1 ]; then echo "Dry run: nothing will be changed."; fi

if [ "$action" = uninstall ]; then
	echo "Removing $SKILL ($scope)"
	unlink_ours "Claude Code" "$claude_target" "$claude_link"
	if [ "$scope" = global ]; then unlink_ours "Antigravity" "$dest" "$ag_link"; fi
	if is_ours "$dest"; then
		run rm -rf "$dest"
		row "Skill" "removed $dest"
	elif [ -e "$dest" ]; then
		warn "$dest does not hold this skill, so it was left alone."
	else
		row "Skill" "not installed at $dest"
	fi
	exit 0
fi

[ -f "$SRC/SKILL.md" ] || die "$SRC/SKILL.md not found. Run install.sh from a clone of the repo."
if [ -e "$dest" ] && ! is_ours "$dest"; then
	die "$dest exists but does not hold this skill. Move it away and re-run."
fi

echo "Installing $SKILL ($scope)"
run mkdir -p "$(dirname "$dest")"
run rm -rf "$dest"
run cp -R "$SRC" "$dest"
row "Skill" "copied to $dest"

# Claude Code does not read .agents/skills, so it needs a link. A --local
# install always gets one, because the repo is shared with other machines.
if [ "$scope" = local ] || has claude || [ -d "$CLAUDE_HOME" ]; then
	link "Claude Code" "$claude_target" "$claude_link"
else
	row "Claude Code" "not found"
fi

row "Codex" "reads $where natively"
row "OpenCode" "reads $where natively"

# The agy CLI (1.5.16+) reads ~/.agents/skills itself. The App and IDE read
# ~/.gemini/config/skills, which the CLI shares, so link the skill there.
if [ "$scope" = local ]; then
	row "Antigravity" "reads .agents/skills natively"
elif [ -d "$HOME/.gemini/config" ]; then
	link "Antigravity" "$dest" "$ag_link"
elif has agy || [ -x "$HOME/.local/bin/agy" ]; then
	row "Antigravity" "agy reads ~/.agents/skills natively"
else
	row "Antigravity" "not found"
fi

if [ -n "$other" ] && [ "$other" != "$dest" ] && [ -d "$other" ]; then
	warn "Also installed at $other. Claude Code runs the global copy and Codex lists both. Remove one with --uninstall."
fi

echo "Done. Use /$SKILL (Claude Code, Antigravity), \$$SKILL (Codex) or @$SKILL (OpenCode),"
echo "or just ask for a bold goal. In a running agy session, run /skills reload first."

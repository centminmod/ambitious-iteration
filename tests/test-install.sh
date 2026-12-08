#!/usr/bin/env bash
# Tests install.sh against a throwaway HOME and Git repo; touches nothing else.
# Run with the bash you want to test, e.g. /bin/bash tests/test-install.sh (3.2).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
sh="${BASH:-bash}"
tmp=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/ai-test.XXXXXX")" && pwd -P)
trap 'rm -rf "$tmp"' EXIT

S=ambitious-iteration
export HOME="$tmp/home" PATH=/usr/bin:/bin GIT_CEILING_DIRECTORIES="$tmp"
unset CLAUDE_CONFIG_DIR
fails=0
check() {
	local name=$1
	shift
	if "$@"; then printf 'ok   %s\n' "$name"; else
		printf 'FAIL %s\n' "$name"
		fails=$((fails + 1))
	fi
}
inst() { "$sh" "$here/install.sh" "$@" >"$tmp/out" 2>&1; }
points() { [ "$(readlink "$2")" = "$1" ]; } # points TARGET LINK
lacks() { case $1 in *"$2"*) return 1 ;; esac; } # lacks TEXT PART

# The description must survive every harness's loader and the shared listing budget.
md="$here/skills/$S/SKILL.md"
desc=$(sed -n 's/^description: //p' "$md")
check "description set" test -n "$desc"
check "description at most 450 chars" test "${#desc}" -le 450
check "description has no colon-space" lacks "$desc" ": "
check "description has no angle brackets" lacks "$desc" "<"
check "description has no closing bracket" lacks "$desc" ">"
check "SKILL.md at most 9000 bytes" test "$(($(wc -c <"$md")))" -le 9000

mkdir -p "$HOME/.claude" "$HOME/.gemini/config" "$tmp/repo/sub" "$tmp/plain"
git -C "$tmp/repo" init -q
cd "$tmp"

check "global install" inst
check "global copy matches source tree" diff -rq "$here/skills/$S" "$HOME/.agents/skills/$S"
check "Claude Code link" points "$HOME/.agents/skills/$S" "$HOME/.claude/skills/$S"
check "Antigravity link" points "$HOME/.agents/skills/$S" "$HOME/.gemini/config/skills/$S"

echo stale >"$HOME/.agents/skills/$S/old.txt"
check "re-run" inst
check "re-run drops stale files" test ! -e "$HOME/.agents/skills/$S/old.txt"
check "re-run keeps links" points "$HOME/.agents/skills/$S" "$HOME/.claude/skills/$S"

rm "$HOME/.claude/skills/$S"
mkdir "$HOME/.claude/skills/$S"
touch "$HOME/.claude/skills/$S/mine"
check "real folder in the way: exit 0" inst
check "real folder kept" test -f "$HOME/.claude/skills/$S/mine"
check "real folder warned" grep -q "left alone" "$tmp/out"
rm -rf "$HOME/.claude/skills/$S"
inst

cd "$tmp/repo/sub"
check "local install from a subfolder" inst --local
check "local copy at repo root" test -f "$tmp/repo/.agents/skills/$S/SKILL.md"
check "local link is relative" points "../../.agents/skills/$S" "$tmp/repo/.claude/skills/$S"
check "local link resolves" test -f "$tmp/repo/.claude/skills/$S/SKILL.md"
check "warns about the global copy" grep -q "Also installed at $HOME/.agents/skills/$S" "$tmp/out"

cd "$tmp/repo"
before=$(find "$HOME" "$tmp/repo" | sort)
check "dry-run install" inst --dry-run
check "dry-run uninstall" inst --local --uninstall --dry-run
check "dry-run changed nothing" test "$before" = "$(find "$HOME" "$tmp/repo" | sort)"

check "local uninstall" inst --local --uninstall
check "local copy removed" test ! -e "$tmp/repo/.agents/skills/$S"
check "local link removed" test ! -L "$tmp/repo/.claude/skills/$S"

cd "$tmp"
ln -sfn /elsewhere "$HOME/.claude/skills/$S"
check "global uninstall" inst --uninstall
check "global copy removed" test ! -e "$HOME/.agents/skills/$S"
check "Antigravity link removed" test ! -L "$HOME/.gemini/config/skills/$S"
check "foreign link kept" points /elsewhere "$HOME/.claude/skills/$S"

rm -rf "$HOME/.claude" "$HOME/.gemini"
check "no harness found: exit 0" inst
check "no Claude Code link made" test ! -e "$HOME/.claude"
check "no Antigravity link made" test ! -e "$HOME/.gemini"

mkdir -p "$tmp/cc"
export CLAUDE_CONFIG_DIR="$tmp/cc"
check "CLAUDE_CONFIG_DIR install" inst
check "link under CLAUDE_CONFIG_DIR" points "$HOME/.agents/skills/$S" "$tmp/cc/skills/$S"
unset CLAUDE_CONFIG_DIR

cd "$tmp/plain"
check "local outside Git" inst --local
check "outside Git warned" grep -q "not in a Git repo" "$tmp/out"
check "outside Git copy in cwd" test -f "$tmp/plain/.agents/skills/$S/SKILL.md"

echo "not ours" >"$tmp/plain/.agents/skills/$S/SKILL.md"
# shellcheck disable=SC2016 # $0 and $1 expand in the inner shell
check "foreign copy refused" sh -c '! "$0" "$1" --local >/dev/null 2>&1' "$sh" "$here/install.sh"
check "foreign copy kept" grep -q "not ours" "$tmp/plain/.agents/skills/$S/SKILL.md"

rc=0
inst --bogus || rc=$?
check "unknown option exits 2" test "$rc" = 2

if [ "$fails" = 0 ]; then echo "All tests passed ($sh)."; else
	echo "$fails test(s) failed ($sh)."
	exit 1
fi

#!/bin/bash
# Copies the shared shopfront app into the case's empty workspace, so trigger
# cases run in a realistic repo instead of an empty folder.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/repo/." .
git init -q
git config user.name eval
git config user.email eval@example.invalid
git add -A
git commit -qm "Initial import"

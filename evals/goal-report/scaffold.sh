#!/bin/bash
# Fills the empty eval workspace with the fixture and the nightly export, then commits it.
set -euo pipefail
case_dir=$(cd "$(dirname "$0")" && pwd)
cp -R "$case_dir/fixture/." .
python3 data/make_events.py --seed 1 >data/events.csv
git init -q
git config user.name eval
git config user.email eval@example.invalid
git add -A
git commit -qm "Initial import"

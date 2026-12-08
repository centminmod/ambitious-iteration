#!/bin/bash
# This case reuses goal-report's fixture, so it runs goal-report's scaffold.
set -euo pipefail
exec bash "$(cd "$(dirname "$0")" && pwd)/../goal-report/scaffold.sh"

#!/bin/bash
# Every trigger case runs in the same shopfront app.
set -euo pipefail
exec bash "$(cd "$(dirname "$0")" && pwd)/../repo.sh"

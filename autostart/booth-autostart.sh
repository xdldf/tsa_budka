#!/usr/bin/env bash
set -euo pipefail

PROJECT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="${BOOTH_LOG:-/tmp/tsa-budka.log}"

cd "$PROJECT/frontend"
exec npm run prod >>"$LOG" 2>&1

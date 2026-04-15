#!/usr/bin/env bash
# Commitizen (команда cz).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"

if command -v uv >/dev/null 2>&1; then
  exec uv run --group dev cz "$@"
fi

if ! command -v cz >/dev/null 2>&1; then
  echo "cz не найден. Установите: pip install commitizen или uv sync --group dev" >&2
  exit 1
fi
exec cz "$@"

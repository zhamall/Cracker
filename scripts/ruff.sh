#!/usr/bin/env bash
# Ruff: по умолчанию проверка src и tests.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"

if command -v uv >/dev/null 2>&1; then
  if [[ $# -eq 0 ]]; then
    exec uv run --group dev ruff check src tests
  fi
  exec uv run --group dev ruff "$@"
fi

if ! command -v ruff >/dev/null 2>&1; then
  echo "ruff не найден. Установите: pip install ruff или uv sync --group dev" >&2
  exit 1
fi
if [[ $# -eq 0 ]]; then
  exec ruff check src tests
fi
exec ruff "$@"

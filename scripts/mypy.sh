#!/usr/bin/env bash
# Статическая проверка типов ([tool.mypy] в pyproject.toml).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"

if command -v uv >/dev/null 2>&1; then
  exec uv run --group dev mypy "$@"
fi

if ! command -v mypy >/dev/null 2>&1; then
  echo "mypy не найден. Установите: pip install mypy или uv sync --group dev" >&2
  exit 1
fi
exec mypy "$@"

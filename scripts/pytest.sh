#!/usr/bin/env bash
# Запуск pytest (группы dev+test через uv, иначе .venv или python из PATH).
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"

if command -v uv >/dev/null 2>&1; then
  exec uv run --group dev --group test pytest "$@"
fi

PYTHON="${ROOT}/.venv/bin/python"
if [[ -x "$PYTHON" ]]; then
  if ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 10) else 1)'; then
    echo "pytest: нужен Python >= 3.10 (в проекте указано 3.12, см. .python-version)." >&2
    echo "Создайте окружение: python3.12 -m venv .venv && pip install -e . && pip install -r requirements-dev или uv sync --all-groups" >&2
    exit 1
  fi
  export PYTHONPATH="${ROOT}/src${PYTHONPATH:+:$PYTHONPATH}"
  exec "$PYTHON" -m pytest "$@"
fi

export PYTHONPATH="${ROOT}/src${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m pytest "$@"

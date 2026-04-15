# Общая настройка: корень репозитория и приоритет .venv/bin в PATH.
# Подключение: source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
if [[ -d "${ROOT}/.venv/bin" ]]; then
  export PATH="${ROOT}/.venv/bin:${PATH}"
fi

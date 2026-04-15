FROM ghcr.io/astral-sh/uv:debian-slim AS base

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_TOOL_BIN_DIR=/usr/local/bin

COPY .python-version pyproject.toml uv.lock alembic.ini ./


# Сборка для запуска тестов

FROM base AS test
RUN uv sync --locked --no-install-project --group test

COPY . .
ENV PYTHONPATH=/app/src
ENV PATH="/app/.venv/bin:$PATH"

ENTRYPOINT []
CMD ["pytest", "tests"]


# Продакшн-образ приложения

FROM base AS prod
RUN uv sync --frozen --no-install-project --no-dev

COPY alembic ./alembic
COPY src ./src
ENV PYTHONPATH=/app/src
ENV PATH="/app/.venv/bin:$PATH"

ENTRYPOINT []
CMD ["python", "-m", "tracker.main"]
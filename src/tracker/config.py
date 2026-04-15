"""Настройки приложения из переменных окружения.

Модуль задаёт объект `Config`, который используется по всему приложению.
Значения читаются из переменных окружения (при локальной разработке — из `.env`).
"""

from enum import StrEnum

from pydantic_settings import BaseSettings, SettingsConfigDict


class LogLevels(StrEnum):
    """Допустимые уровни логирования приложения."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Config(BaseSettings):
    """Типизированные настройки приложения.

    Все поля берутся из переменных окружения. Файл `.env` удобен для локальной разработки.
    """

    LOG_LEVEL: LogLevels

    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASS: str

    BOT_TOKEN: str

    #: Таймаут одного HTTP-запроса к Telegram Bot API, секунды (медленная сеть / DNS в Docker).
    TELEGRAM_REQUEST_TIMEOUT: float = 120.0

    #: Необязательный HTTP(S) или SOCKS-прокси для API Telegram,
    #: если `api.telegram.org` недоступен напрямую.
    TELEGRAM_HTTP_PROXY: str | None = None

    @property
    def DB_URL(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=".env", extra="allow")


config = Config()

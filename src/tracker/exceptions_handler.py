"""Обработчики ошибок Aiogram для бота."""

from __future__ import annotations

from aiogram import Bot
from aiogram.types import ErrorEvent, Update

from tracker.core.dynamic_json.exceptions import (
    AttributeException,
    TypeException,
    ValidationException,
)
from tracker.exceptions import NotFoundException


def get_chat_info(update: Update) -> tuple[int | None, Bot | None]:
    """Извлечь chat_id и экземпляр бота из разных типов Update."""

    chat_id: int | None = None
    bot: Bot | None = None
    if update.message:
        chat_id = update.message.chat.id
        bot = update.message.bot
    elif update.callback_query and update.callback_query.message:
        chat_id = update.callback_query.message.chat.id
        bot = update.callback_query.message.bot
    return chat_id, bot


async def dynamic_json_exceptions_handler(event: ErrorEvent) -> bool:
    """Обработать исключения dynamic-json и ответить пользователю."""

    chat_id, bot = get_chat_info(event.update)
    exception = event.exception
    if chat_id and bot:
        match exception:
            case TypeException() | ValidationException():
                await bot.send_message(chat_id, str(exception))
            case AttributeException() | _:
                await bot.send_message(
                    chat_id, "Произошла непредвиденная ошибка ошибка"
                )
    # здесь можно добавить логирование
    return True


async def service_exceptions_handler(event: ErrorEvent) -> bool:
    """Обработать исключения сервисного слоя и ответить пользователю."""

    chat_id, bot = get_chat_info(event.update)
    exception = event.exception
    if chat_id and bot:
        match exception:
            case NotFoundException():
                await bot.send_message(chat_id, str(exception))
            case _:
                await bot.send_message(
                    chat_id, "Произошла непредвиденная ошибка ошибка"
                )
    # здесь можно добавить логирование
    return True

"""Исключения при валидации в `DynamicJson`."""

from __future__ import annotations

from typing import Any


class DynamicJsonException(Exception):
    """Базовое исключение ошибок dynamic-json."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class AttributeException(DynamicJsonException):
    """Нет обязательного атрибута или он задан неверно."""

    pass


class TypeException(DynamicJsonException):
    """У поля неподдерживаемый тип."""

    pass


class ValidationException(DynamicJsonException):
    """Ошибка валидации модели Pydantic."""

    def __init__(self, message: str, errors: list[dict[str, Any]]) -> None:
        formatted_errors = []
        for error in errors:
            location = "->".join(str(item) for item in error["loc"])
            error_message = str(error.get("msg", "")).strip()
            formatted_errors.append(f"{location}: {error_message}")
        error_details = "; ".join(formatted_errors)
        full_message = f"{message} {error_details}"
        super().__init__(full_message)

"""Типы для описания динамической JSON-структуры трекера."""

from __future__ import annotations

from typing import Literal, NotRequired, TypedDict

FieldDataType = Literal["int", "float", "string", "enum"]
field_types_list: list[FieldDataType] = ["int", "float", "string", "enum"]


# TODO: переписать на dataclass
class FieldDefinition(TypedDict):
    """Описание одного поля в структуре трекера."""

    type: FieldDataType
    values: NotRequired[list[str] | None]  # только для типа enum


FieldType = dict[str, FieldDefinition]

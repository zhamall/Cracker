from enum import StrEnum, auto

from tracker.core.dynamic_json import DynamicJson
from tracker.core.dynamic_json.types import FieldDataType
from tracker.schemas import (
    TrackerCreate,
    TrackerResponse,
    TrackerStructureCreate,
)
from tracker.services.database import TrackerService, UserService

__all__ = [
    "CreateTrackerDraftUseCase",
    "ProcessEnumValuesUseCase",
    "ProcessFieldNameUseCase",
    "FinishTrackerCreation",
]


class CreateTrackerDraftUseCase:
    """Формирует DTO для создания трекера."""

    class Error(StrEnum):
        NO_TEXT = auto()

    def execute(
        self, name: str | None, user_id: str
    ) -> tuple[TrackerCreate | None, Error | None]:
        """Формирует DTO для создания трекера.

        Args:
            name: Имя трекера.

        Returns:
            Кортеж: DTO с именем и пустой структурой полей (или None при ошибке)
            и код ошибки (или None при успехе).
        """
        if not name or not (name := name.strip()):
            return None, self.Error.NO_TEXT
        return (
            TrackerCreate(
                name=name, user_id=user_id, structure=TrackerStructureCreate(data={})
            ),
            None,
        )


class ProcessEnumValuesUseCase:
    """Проверяет варианты enum, введённые пользователем."""

    class Error(StrEnum):
        NO_TEXT = auto()
        WRONG_COUNT = auto()

    def execute(self, text: str | None) -> tuple[list[str], Error | None]:
        """Проверяет варианты enum, введённые пользователем.

        Args:
            text: Текст пользователя.

        Returns:
            Список значений enum (пустой при ошибке) и код ошибки (или None при успехе).
        """
        if not text or not (text := text.strip()):
            return ([], self.Error.NO_TEXT)

        items = map(str.strip, text.split("/"))
        options = list(filter(lambda x: x, dict.fromkeys(items)))
        if len(options) < 2:
            return (list(options), self.Error.WRONG_COUNT)
        return (list(options), None)


class ProcessFieldNameUseCase:
    """Проверяет имя поля и обновляет структуру трекера."""

    class Error(StrEnum):
        NO_TEXT = auto()
        ALREADY_EXISTS = auto()
        WRONG_STRUCTURE = auto()

    def execute(
        self,
        tracker: TrackerCreate,
        field_name: str | None,
        field_type: FieldDataType,
        enum_values: list[str] | None = None,
    ) -> tuple[TrackerCreate | None, Error | None]:
        """Проверяет имя поля и обновляет структуру трекера.

        Args:
            tracker: DTO трекера, который нужно обновить.
            field_name: Имя поля.
            field_type: Тип поля.
            enum_values: Значения enum; используются только если тип поля `enum`.

        Returns:
            Обновлённый DTO трекера (или None при ошибке) и код ошибки (или None при успехе).
        """
        enum_values = enum_values or []
        if not field_name or not (field_name := field_name.strip()):
            return (None, self.Error.NO_TEXT)
        if field_name in tracker.structure.data:
            return (None, self.Error.ALREADY_EXISTS)
        if (field_type == "enum" and not enum_values) or (
            field_type != "enum" and enum_values
        ):
            return (None, self.Error.WRONG_STRUCTURE)

        tracker.structure.data[field_name] = {"type": field_type}
        if field_type == "enum" and enum_values:
            tracker.structure.data[field_name]["values"] = enum_values

        return (tracker, None)


class FinishTrackerCreation:
    """Завершает создание трекера: проверка структуры и сохранение в БД."""

    class Error(StrEnum):
        AT_LEAST_ONE_FIELD_REQUIRED = auto()

    def __init__(
        self, tracker_service: TrackerService, user_service: UserService
    ) -> None:
        self.tracker_service = tracker_service
        self.user_service = user_service

    async def execute(
        self, tracker: TrackerCreate
    ) -> tuple[TrackerResponse | None, Error | None]:
        """Проверяет структуру трекера и создаёт запись в БД.

        Args:
            tracker: DTO трекера.

        Returns:
            Созданный DTO трекера (или None при ошибке) и код ошибки (или None при успехе).
        """
        if len(tracker.structure.data) == 0:
            return None, self.Error.AT_LEAST_ONE_FIELD_REQUIRED

        user = await self.user_service.get(tracker.user_id)
        if user is None:
            user = await self.user_service.create(tracker.user_id)

        DynamicJson.from_fields(fields=tracker.structure.data)
        created_tracker = await self.tracker_service.create(tracker=tracker)
        return created_tracker, None

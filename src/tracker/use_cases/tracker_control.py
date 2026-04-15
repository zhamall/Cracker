from enum import StrEnum, auto

from tracker.core.dynamic_json import DynamicJson
from tracker.schemas import TrackerResponse
from tracker.schemas.tracker import TrackerDataCreate
from tracker.services.database import TrackerService

__all__ = [
    "GetUserTrackersUseCase",
    "ValidateTrackingMessageUseCase",
    "HandleFieldValueUseCase",
]


class GetUserTrackersUseCase:
    """Возвращает список трекеров пользователя."""

    class Error(StrEnum):
        NO_TRACKERS = auto()

    def __init__(self, tracker_service: TrackerService) -> None:
        self.tracker_service = tracker_service

    async def execute(self, user_id: str) -> tuple[list[TrackerResponse], Error | None]:
        """Возвращает список трекеров пользователя.

        Args:
            user_id: Идентификатор пользователя.

        Returns:
            Список трекеров (пустой при ошибке) и код ошибки (или None при успехе).
        """
        trackers = await self.tracker_service.get_by_user_id(user_id=user_id)
        if not trackers:
            return [], self.Error.NO_TRACKERS
        return trackers, None


class ValidateTrackingMessageUseCase:
    """Проверяет сообщение пользователя для начала ввода данных по трекеру."""

    class Error(StrEnum):
        NO_TEXT = auto()

    def execute(self, text: str | None) -> tuple[str, Error | None]:
        """Проверяет сообщение пользователя для начала ввода данных по трекеру.

        Args:
            text: Ввод пользователя.

        Returns:
            Имя трекера (пустая строка при ошибке) и код ошибки (или None при успехе).
        """
        if not text or not (text := text.strip()):
            return "", self.Error.NO_TEXT
        parts = text.split(maxsplit=1)
        if len(parts) < 2:
            return "", self.Error.NO_TEXT
        tracker_name = parts[1].strip()
        return tracker_name, None


class HandleFieldValueUseCase:
    """Проверяет значение поля; при заполнении всех полей валидирует и сохраняет запись."""

    class Error(StrEnum):
        NO_TEXT = auto()

    def __init__(self, tracker_service: TrackerService) -> None:
        self.tracker_service = tracker_service

    async def execute(
        self,
        tracker: TrackerResponse,
        field_name: str,
        field_value: str | None,
        field_values: dict[str, str],
    ) -> tuple[bool, Error | None]:
        """Проверяет значение поля; при заполнении всех полей валидирует и сохраняет запись.

        Args:
            tracker: DTO трекера.
            field_name: Имя поля.
            field_value: Значение поля.
            field_values: Уже введённые пары имя поля — значение.

        Returns:
            True, если запись сохранена; False, если ещё не все поля или при ошибке ввода;
            второй элемент — код ошибки (или None при успехе).
        """
        # TODO: разделить валидацию и сохранение
        if not field_value or not (field_value := field_value.strip()):
            return False, self.Error.NO_TEXT
        dj = DynamicJson.from_fields(fields=tracker.structure.data)
        dj.validate_one_field(field_name=field_name, field_value=field_value)
        if len(field_values) == len(tracker.structure.data):
            dj.validate(field_values)
            await self.tracker_service.add_data(
                TrackerDataCreate(tracker_id=tracker.id, data=field_values)
            )
            return True, None
        return False, None

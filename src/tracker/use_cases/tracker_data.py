import csv
from datetime import datetime
from enum import StrEnum, auto
from io import BytesIO, TextIOWrapper
from uuid import UUID

from tracker.schemas.result import StatisticsTrackerData
from tracker.schemas.tracker import TrackerResponse
from tracker.services.database import DataService

__all__ = [
    "GetCSVUseCase",
    "GetStatisticsUseCase",
    "ValidatePeriodValueUseCase",
    "HandleFieldUseCase",
    "SplitFieldsByTypeUseCase",
]


class GetCSVUseCase:
    """Формирует CSV-файл с данными трекера в памяти (BytesIO)."""

    def __init__(self, data_service: DataService) -> None:
        self.data_service = data_service

    async def execute(
        self,
        tracker_id: UUID,
        from_date: datetime | None = None,
        exclude_fields: list[str] | None = None,
    ) -> BytesIO | None:
        """Возвращает BytesIO с содержимым CSV.

        Args:
            tracker_id: Идентификатор трекера.
            from_date: Нижняя граница по дате; если None — без отсечения с начала.
            exclude_fields: Поля, которые не попадут в выгрузку; None или пусто — все поля.

        Returns:
            Буфер BytesIO с CSV или None, если данных нет.
        """
        res = await self.data_service.get_all_data(
            tracker_id=tracker_id,
            from_date=from_date,
            exclude_fields=exclude_fields,
        )
        if len(res) == 0:
            return None

        csv_buffer = BytesIO()
        text_buffer = TextIOWrapper(csv_buffer, encoding="utf-8", newline="")
        writer = csv.writer(text_buffer)
        writer.writerow(["date", *res[0].value.keys()])
        for i in res:
            row = [i.date, *i.value.values()]
            writer.writerow(row)
        text_buffer.flush()
        csv_buffer.seek(0)
        text_buffer.detach()
        return csv_buffer


class GetStatisticsUseCase:
    """Статистика по трекеру для выбранных полей."""

    class Error(StrEnum):
        NO_FIELDS = auto()

    def __init__(self, data_service: DataService) -> None:
        self.data_service = data_service

    async def execute(
        self,
        tracker_id: UUID,
        numeric_fields: list[str],
        categorical_fields: list[str],
        from_date: datetime | None = None,
    ) -> tuple[list[StatisticsTrackerData], Error | None]:
        """Статистика по трекеру для выбранных полей.

        Args:
            tracker_id: Идентификатор трекера.
            numeric_fields: Числовые поля (int или float).
            categorical_fields: Категориальные поля (string или enum).
            from_date: Отсечение по дате снизу; по умолчанию None.

        Returns:
            Список DTO статистики по полям (пустой при ошибке) и код ошибки (или None при успехе).
        """
        if not numeric_fields and not categorical_fields:
            return [], self.Error.NO_FIELDS
        stats = await self.data_service.get_statistics(
            tracker_id=tracker_id,
            numeric_fields=numeric_fields,
            categorical_fields=categorical_fields,
            from_date=from_date,
        )
        return stats, None


class ValidatePeriodValueUseCase:
    """Проверяет ввод пользователя и извлекает целое число (период)."""

    class Error(StrEnum):
        NO_TEXT = auto()
        WRONG_VALUE = auto()

    def execute(self, text: str | None) -> tuple[int, Error | None]:
        """Проверяет ввод пользователя и извлекает целое число.

        Args:
            text: Введённый текст или None.

        Returns:
            Распарсенное число (-1 при ошибке) и код ошибки (или None при успехе).
        """
        if not text or not (text := text.strip()):
            return -1, self.Error.NO_TEXT
        try:
            period_value = int(text)
        except Exception:
            return -1, self.Error.WRONG_VALUE
        if period_value <= 0:
            return -1, self.Error.WRONG_VALUE
        return period_value, None


class HandleFieldUseCase:
    """Добавляет или убирает поле в списке выбранных и формирует текст ответа."""

    def execute(
        self, field_name: str, selected_fields: list[str]
    ) -> tuple[list[str], str]:
        """Добавляет или убирает поле в списке выбранных и формирует текст ответа.

        Args:
            field_name: Имя поля.
            selected_fields: Текущий список выбранных полей.

        Returns:
            Обновлённый список выбранных полей и текст для ответа пользователю.
        """
        # TODO: вынести форматирование текста в отдельный сценарий
        if field_name in selected_fields:
            selected_fields.remove(field_name)
        else:
            selected_fields.append(field_name)

        fields_text = "\n".join([f"- {i}" for i in selected_fields])
        return selected_fields, fields_text


class SplitFieldsByTypeUseCase:
    """Делит выбранные поля на числовые и категориальные."""

    def execute(
        self, selected_fields: list[str], tracker: TrackerResponse
    ) -> tuple[list[str], list[str]]:
        """Делит выбранные поля на числовые и категориальные.

        Args:
            selected_fields: Имена выбранных полей.
            tracker: DTO трекера со структурой.

        Returns:
            Список числовых полей и список категориальных полей.
        """
        numeric_fields = [
            i
            for i in selected_fields
            if tracker.structure.data[i]["type"] in ("int", "float")
        ]
        categorical_fields = [
            i
            for i in selected_fields
            if tracker.structure.data[i]["type"] in ("string", "enum")
        ]
        return numeric_fields, categorical_fields

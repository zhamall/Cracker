# общие ключи
ST_TRACKER_ID = "tracker_id"  # uuid выбранного трекера

# ввод данных по трекеру
ST_TR_CURRENT_TRACKER = "current_tracker"  # json выбранного трекера
ST_TR_CURRENT_FIELD = "current_field"  # имя текущего поля
ST_TR_FIELD_VALUES = "field_values"  # словарь имя поля -> значение

# получение данных (csv, статистика и т.д.)
ST_DT_ACTION = "action"  # действие (csv, статистика, ...)
ST_DT_PERIOD_TYPE = "period_type"  # тип периода (минуты, дни, ...)
ST_DT_PERIOD_VALUE = "period_value"  # длина периода, целое число
ST_DT_SELECTED_FIELDS = "selected_fields"  # список выбранных полей для выгрузки

# создание трекера
ST_CR_TRACKER = "tracker"  # черновик структуры трекера
ST_CR_CUR_FIELD_TYPE = "current_field_type"  # тип текущего поля (int, enum, ...)
ST_CR_CUR_ENUM_VALUES = (
    "current_enum_values"  # варианты enum для текущего поля (только для типа enum)
)

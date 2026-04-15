from datetime import UTC, datetime
from typing import Literal

from tracker.presentation.constants import PERIOD_DELTAS


def convert_date(
    date_type: Literal["years", "months", "weeks", "days", "hours", "minutes"],
    count: int,
) -> datetime:
    return datetime.now(UTC) - PERIOD_DELTAS[date_type](count)

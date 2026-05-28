from decimal import Decimal

import pytest

from app.domain.status import (
    CostStatus,
    ScheduleStatus,
    classify_cost,
    classify_schedule,
    cost_message,
    schedule_message,
)


@pytest.mark.parametrize(
    ("cpi", "expected"),
    [
        (None, CostStatus.NOT_STARTED),
        (Decimal("1.10"), CostStatus.UNDER_BUDGET),
        (Decimal("1.00"), CostStatus.ON_BUDGET),
        (Decimal("0.95"), CostStatus.ON_BUDGET),     # within tolerance band
        (Decimal("0.85"), CostStatus.OVER_BUDGET),
        (Decimal("0.00"), CostStatus.OVER_BUDGET),
    ],
)
def test_classify_cost(cpi, expected):
    assert classify_cost(cpi) is expected


@pytest.mark.parametrize(
    ("spi", "expected"),
    [
        (None, ScheduleStatus.NOT_PLANNED),
        (Decimal("1.10"), ScheduleStatus.AHEAD_OF_SCHEDULE),
        (Decimal("1.00"), ScheduleStatus.ON_SCHEDULE),
        (Decimal("0.95"), ScheduleStatus.ON_SCHEDULE),  # within tolerance band
        (Decimal("0.85"), ScheduleStatus.BEHIND_SCHEDULE),
    ],
)
def test_classify_schedule(spi, expected):
    assert classify_schedule(spi) is expected


def test_messages_are_spanish_strings():
    assert cost_message(CostStatus.OVER_BUDGET) == "Sobre presupuesto"
    assert schedule_message(ScheduleStatus.BEHIND_SCHEDULE) == "Atrasado"

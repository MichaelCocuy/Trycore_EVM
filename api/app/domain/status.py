from decimal import Decimal
from enum import Enum

ATTENTION_LOWER = Decimal("0.90")  # below → over/behind
ON_TARGET_UPPER = Decimal("1.00")  # >= → under/ahead


class CostStatus(str, Enum):
    UNDER_BUDGET = "UNDER_BUDGET"
    ON_BUDGET = "ON_BUDGET"
    OVER_BUDGET = "OVER_BUDGET"
    NOT_STARTED = "NOT_STARTED"


class ScheduleStatus(str, Enum):
    AHEAD_OF_SCHEDULE = "AHEAD_OF_SCHEDULE"
    ON_SCHEDULE = "ON_SCHEDULE"
    BEHIND_SCHEDULE = "BEHIND_SCHEDULE"
    NOT_PLANNED = "NOT_PLANNED"


_COST_MESSAGES = {
    CostStatus.UNDER_BUDGET: "Bajo presupuesto",
    CostStatus.ON_BUDGET: "En presupuesto",
    CostStatus.OVER_BUDGET: "Sobre presupuesto",
    CostStatus.NOT_STARTED: "Sin costo registrado",
}

_SCHEDULE_MESSAGES = {
    ScheduleStatus.AHEAD_OF_SCHEDULE: "Adelantado",
    ScheduleStatus.ON_SCHEDULE: "En cronograma",
    ScheduleStatus.BEHIND_SCHEDULE: "Atrasado",
    ScheduleStatus.NOT_PLANNED: "Sin avance planificado",
}


def classify_cost(cpi: Decimal | None) -> CostStatus:
    if cpi is None:
        return CostStatus.NOT_STARTED
    if cpi >= ON_TARGET_UPPER:
        return CostStatus.UNDER_BUDGET if cpi > ON_TARGET_UPPER else CostStatus.ON_BUDGET
    if cpi >= ATTENTION_LOWER:
        return CostStatus.ON_BUDGET
    return CostStatus.OVER_BUDGET


def classify_schedule(spi: Decimal | None) -> ScheduleStatus:
    if spi is None:
        return ScheduleStatus.NOT_PLANNED
    if spi >= ON_TARGET_UPPER:
        return (
            ScheduleStatus.AHEAD_OF_SCHEDULE
            if spi > ON_TARGET_UPPER
            else ScheduleStatus.ON_SCHEDULE
        )
    if spi >= ATTENTION_LOWER:
        return ScheduleStatus.ON_SCHEDULE
    return ScheduleStatus.BEHIND_SCHEDULE


def cost_message(status: CostStatus) -> str:
    return _COST_MESSAGES[status]


def schedule_message(status: ScheduleStatus) -> str:
    return _SCHEDULE_MESSAGES[status]

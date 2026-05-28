from dataclasses import dataclass
from decimal import Decimal, getcontext

from app.domain.status import (
    CostStatus,
    ScheduleStatus,
    classify_cost,
    classify_schedule,
)

getcontext().prec = 28
ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class EvmResult:
    pv: Decimal
    ev: Decimal
    cv: Decimal
    sv: Decimal
    cpi: Decimal | None
    spi: Decimal | None
    eac: Decimal | None
    vac: Decimal | None
    cost_status: CostStatus
    schedule_status: ScheduleStatus


def _safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal | None:
    if denominator == ZERO:
        return None
    return (numerator / denominator).quantize(Decimal("0.0000000001"))


def calculate(
    *,
    bac: Decimal,
    planned_percent: Decimal,
    actual_percent: Decimal,
    actual_cost: Decimal,
) -> EvmResult:
    pv = (planned_percent * bac).quantize(Decimal("0.01"))
    ev = (actual_percent * bac).quantize(Decimal("0.01"))
    cv = (ev - actual_cost).quantize(Decimal("0.01"))
    sv = (ev - pv).quantize(Decimal("0.01"))

    cpi = _safe_divide(ev, actual_cost)
    spi = _safe_divide(ev, pv)

    eac: Decimal | None
    vac: Decimal | None
    if cpi is None or cpi == ZERO:
        eac = None
        vac = None
    else:
        eac = (bac / cpi).quantize(Decimal("0.01"))
        vac = (bac - eac).quantize(Decimal("0.01"))

    return EvmResult(
        pv=pv, ev=ev, cv=cv, sv=sv,
        cpi=cpi, spi=spi, eac=eac, vac=vac,
        cost_status=classify_cost(cpi),
        schedule_status=classify_schedule(spi),
    )

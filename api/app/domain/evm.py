"""Pure Earned Value Management calculation.

This module implements the EVM indicators (PV, EV, CV, SV, CPI, SPI, EAC, VAC)
as a pure function over ``Decimal`` inputs. It is intentionally isolated from
the rest of the project — see ``docs/adr/0003-evm-como-dominio-puro.md``.

Rounding follows financial convention via ``ROUND_HALF_UP`` for every
quantized output. Monetary values use two decimal places; ratios use ten.

Null semantics for the four edge cases:

* ``AC = 0``     → ``CPI = None`` (and therefore ``EAC = None``, ``VAC = None``).
                  Status is ``CostStatus.NOT_STARTED``.
* ``PV = 0``     → ``SPI = None``. Status is ``ScheduleStatus.NOT_PLANNED``.
* ``EV = 0``     → ``CPI = 0`` when ``AC > 0`` (division is well-defined).
                  Status is ``CostStatus.OVER_BUDGET`` and ``EAC = None``.
* ``CPI = 0``    → ``EAC = None`` and ``VAC = None`` (cannot extrapolate).

Inputs must be non-negative; validation is the caller's responsibility (the
API surface validates via Pydantic at the boundary).
"""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain.status import (
    CostStatus,
    ScheduleStatus,
    classify_cost,
    classify_schedule,
)

ZERO = Decimal("0")
MONEY_QUANTUM = Decimal("0.01")
RATIO_QUANTUM = Decimal("0.0000000001")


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


@dataclass(frozen=True)
class ActivityInputs:
    bac: Decimal
    planned_percent: Decimal
    actual_percent: Decimal
    actual_cost: Decimal


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)


def _safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal | None:
    if denominator == ZERO:
        return None
    return (numerator / denominator).quantize(RATIO_QUANTUM, rounding=ROUND_HALF_UP)


def calculate(
    *,
    bac: Decimal,
    planned_percent: Decimal,
    actual_percent: Decimal,
    actual_cost: Decimal,
) -> EvmResult:
    """Compute the eight EVM indicators for a single activity.

    Args:
        bac: Budget at completion.
        planned_percent: Fraction of work planned to be done as of the cut-off date.
        actual_percent: Fraction of work actually done.
        actual_cost: Cost incurred to date.

    Returns:
        An immutable ``EvmResult`` with PV, EV, CV, SV, CPI, SPI, EAC, VAC, and
        the two interpretation enums.
    """
    pv = _money(planned_percent * bac)
    ev = _money(actual_percent * bac)
    cv = _money(ev - actual_cost)
    sv = _money(ev - pv)

    cpi = _safe_divide(ev, actual_cost)
    spi = _safe_divide(ev, pv)

    eac: Decimal | None
    vac: Decimal | None
    if cpi is None or cpi == ZERO:
        eac = None
        vac = None
    else:
        eac = _money(bac / cpi)
        vac = _money(bac - eac)

    return EvmResult(
        pv=pv,
        ev=ev,
        cv=cv,
        sv=sv,
        cpi=cpi,
        spi=spi,
        eac=eac,
        vac=vac,
        cost_status=classify_cost(cpi),
        schedule_status=classify_schedule(spi),
    )


def consolidate(activities: Iterable[ActivityInputs]) -> EvmResult:
    """Aggregate EVM across activities then derive ratios.

    Sums PV, EV, AC, BAC across the input activities and computes consolidated
    indicators from the totals. Never averages per-activity ratios — that would
    ignore weighting.
    """
    total_bac = ZERO
    total_pv = ZERO
    total_ev = ZERO
    total_ac = ZERO

    for activity in activities:
        total_bac += activity.bac
        total_pv += activity.planned_percent * activity.bac
        total_ev += activity.actual_percent * activity.bac
        total_ac += activity.actual_cost

    pv = _money(total_pv)
    ev = _money(total_ev)
    cv = _money(ev - total_ac)
    sv = _money(ev - pv)

    cpi = _safe_divide(ev, total_ac)
    spi = _safe_divide(ev, pv)

    eac: Decimal | None
    vac: Decimal | None
    if cpi is None or cpi == ZERO:
        eac = None
        vac = None
    else:
        eac = _money(total_bac / cpi)
        vac = _money(total_bac - eac)

    return EvmResult(
        pv=pv,
        ev=ev,
        cv=cv,
        sv=sv,
        cpi=cpi,
        spi=spi,
        eac=eac,
        vac=vac,
        cost_status=classify_cost(cpi),
        schedule_status=classify_schedule(spi),
    )

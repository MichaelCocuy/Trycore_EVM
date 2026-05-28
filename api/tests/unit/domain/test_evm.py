from decimal import Decimal

import pytest

from app.domain.evm import ActivityInputs, EvmResult, calculate, consolidate
from app.domain.status import CostStatus, ScheduleStatus


def D(value: str | int) -> Decimal:
    return Decimal(str(value))


@pytest.mark.parametrize(
    ("name", "bac", "p", "a", "ac", "expected"),
    [
        # Healthy: 50% planned == 50% real, costs match.
        (
            "healthy",
            D(1000),
            D("0.5"),
            D("0.5"),
            D(500),
            EvmResult(
                pv=D(500),
                ev=D(500),
                cv=D(0),
                sv=D(0),
                cpi=D(1),
                spi=D(1),
                eac=D(1000),
                vac=D(0),
                cost_status=CostStatus.ON_BUDGET,
                schedule_status=ScheduleStatus.ON_SCHEDULE,
            ),
        ),
        # Behind & over-cost: planned 60%, actual 40%, spent 500.
        (
            "over_and_behind",
            D(1000),
            D("0.6"),
            D("0.4"),
            D(500),
            EvmResult(
                pv=D(600),
                ev=D(400),
                cv=D(-100),
                sv=D(-200),
                cpi=D("0.8"),
                spi=D("0.6666666667"),
                eac=D("1250"),
                vac=D(-250),
                cost_status=CostStatus.OVER_BUDGET,
                schedule_status=ScheduleStatus.BEHIND_SCHEDULE,
            ),
        ),
        # Ahead & efficient: planned 40%, actual 50%, spent 400.
        (
            "ahead_and_efficient",
            D(1000),
            D("0.4"),
            D("0.5"),
            D(400),
            EvmResult(
                pv=D(400),
                ev=D(500),
                cv=D(100),
                sv=D(100),
                cpi=D("1.25"),
                spi=D("1.25"),
                eac=D(800),
                vac=D(200),
                cost_status=CostStatus.UNDER_BUDGET,
                schedule_status=ScheduleStatus.AHEAD_OF_SCHEDULE,
            ),
        ),
    ],
)
def test_calculate_canonical_cases(name, bac, p, a, ac, expected):
    result = calculate(bac=bac, planned_percent=p, actual_percent=a, actual_cost=ac)
    assert result.pv == expected.pv, f"{name}: pv"
    assert result.ev == expected.ev, f"{name}: ev"
    assert result.cv == expected.cv, f"{name}: cv"
    assert result.sv == expected.sv, f"{name}: sv"
    assert result.cpi == expected.cpi, f"{name}: cpi"
    assert result.spi == expected.spi, f"{name}: spi"
    assert result.eac == expected.eac, f"{name}: eac"
    assert result.vac == expected.vac, f"{name}: vac"
    assert result.cost_status is expected.cost_status, f"{name}: cost_status"
    assert result.schedule_status is expected.schedule_status, f"{name}: schedule_status"


def test_calculate_ac_zero_yields_null_cost_metrics():
    """AC=0: actividad sin costo aún → CPI/EAC/VAC nulos + NOT_STARTED."""
    result = calculate(bac=D(1000), planned_percent=D("0.2"), actual_percent=D(0), actual_cost=D(0))
    assert result.pv == D(200)
    assert result.ev == D(0)
    assert result.cv == D(0)
    assert result.sv == D(-200)
    assert result.cpi is None
    assert result.eac is None
    assert result.vac is None
    assert result.cost_status is CostStatus.NOT_STARTED


def test_calculate_pv_zero_yields_null_spi():
    """PV=0 (porque planned_percent=0): SPI nulo + NOT_PLANNED."""
    result = calculate(
        bac=D(1000), planned_percent=D(0), actual_percent=D("0.1"), actual_cost=D(50)
    )
    assert result.pv == D(0)
    assert result.spi is None
    assert result.schedule_status is ScheduleStatus.NOT_PLANNED


def test_calculate_ev_zero_with_ac_positive_yields_cpi_zero():
    """Gastado sin avance: CPI=0, OVER_BUDGET."""
    result = calculate(
        bac=D(1000), planned_percent=D("0.5"), actual_percent=D(0), actual_cost=D(300)
    )
    assert result.ev == D(0)
    assert result.cpi == D(0)
    assert result.cost_status is CostStatus.OVER_BUDGET


def test_calculate_ac_greater_than_bac_is_valid_overrun():
    """Spent more than BAC: this is exactly what EVM is designed to detect."""
    result = calculate(
        bac=D(1000), planned_percent=D("0.5"), actual_percent=D("0.5"), actual_cost=D(1500)
    )
    assert result.cv == D(-1000)
    assert result.cpi == D("0.3333333333")
    assert result.cost_status is CostStatus.OVER_BUDGET


def test_calculate_actual_percent_one_with_ac_positive():
    """100% complete, with cost: CPI captures efficiency."""
    result = calculate(bac=D(1000), planned_percent=D(1), actual_percent=D(1), actual_cost=D(800))
    assert result.ev == D(1000)
    assert result.cpi == D("1.25")
    assert result.eac == D(800)
    assert result.cost_status is CostStatus.UNDER_BUDGET


def test_consolidate_empty_yields_zeros_and_no_activities_status():
    """Project with no activities → all totals zero, statuses NOT_STARTED / NOT_PLANNED."""
    result = consolidate([])
    assert result.pv == D(0)
    assert result.ev == D(0)
    assert result.cpi is None
    assert result.spi is None
    assert result.cost_status is CostStatus.NOT_STARTED
    assert result.schedule_status is ScheduleStatus.NOT_PLANNED


def test_consolidate_does_not_average_ratios():
    """
    Two activities with very different weights. Verify that consolidation
    aggregates magnitudes (Σ EV, Σ AC) first and divides at the end —
    not the (wrong) approach of averaging the per-activity CPIs.

    Activities:
      A: BAC=200, planned=100%, actual=100%, AC=100  → EV=200, CPI=2.0
      B: BAC=800, planned=100%, actual=50%,  AC=800  → EV=400, CPI=0.5
    Naive average CPI = (2.0 + 0.5) / 2 = 1.25
    Correct project CPI = (200 + 400) / (100 + 800) = 600 / 900 = 0.6667
    Must NOT equal 1.25.
    """
    activities = [
        ActivityInputs(bac=D(200), planned_percent=D(1), actual_percent=D(1), actual_cost=D(100)),
        ActivityInputs(
            bac=D(800), planned_percent=D(1), actual_percent=D("0.5"), actual_cost=D(800)
        ),
    ]
    result = consolidate(activities)
    assert result.cpi == D("0.6666666667")  # NOT 1.25


def test_consolidate_aggregates_then_divides():
    """Three canonical activities — verify totals.

    A: BAC=1000, planned=50%, actual=50%, AC=500
    B: BAC=2000, planned=60%, actual=40%, AC=1300
    C: BAC=800,  planned=30%, actual=40%, AC=220
    PV = 500 + 1200 + 240 = 1940
    EV = 500 + 800 + 320 = 1620
    AC = 500 + 1300 + 220 = 2020
    BAC = 1000 + 2000 + 800 = 3800
    CPI = 1620/2020 ≈ 0.8019801980
    SPI = 1620/1940 ≈ 0.8350515464
    CV = 1620 - 2020 = -400
    SV = 1620 - 1940 = -320
    """
    activities = [
        ActivityInputs(
            bac=D(1000), planned_percent=D("0.5"), actual_percent=D("0.5"), actual_cost=D(500)
        ),
        ActivityInputs(
            bac=D(2000), planned_percent=D("0.6"), actual_percent=D("0.4"), actual_cost=D(1300)
        ),
        ActivityInputs(
            bac=D(800), planned_percent=D("0.3"), actual_percent=D("0.4"), actual_cost=D(220)
        ),
    ]
    result = consolidate(activities)
    assert result.pv == D(1940)
    assert result.ev == D(1620)
    assert result.cv == D(-400)
    assert result.sv == D(-320)
    assert result.cpi == D("0.8019801980")
    assert result.spi == D("0.8350515464")

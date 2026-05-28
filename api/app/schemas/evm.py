from decimal import Decimal

from pydantic import BaseModel, Field

from app.domain.status import CostStatus, ScheduleStatus


class EvmSchema(BaseModel):
    pv: Decimal = Field(..., description="Planned Value: planned_percent * BAC")
    ev: Decimal = Field(..., description="Earned Value: actual_percent * BAC")
    cv: Decimal = Field(..., description="Cost Variance: EV - AC")
    sv: Decimal = Field(..., description="Schedule Variance: EV - PV")
    cpi: Decimal | None = Field(
        ..., description="Cost Performance Index: EV / AC (null when AC is zero)"
    )
    spi: Decimal | None = Field(
        ..., description="Schedule Performance Index: EV / PV (null when PV is zero)"
    )
    eac: Decimal | None = Field(..., description="Estimate at Completion: BAC / CPI")
    vac: Decimal | None = Field(..., description="Variance at Completion: BAC - EAC")
    cost_status: CostStatus
    cost_message: str
    schedule_status: ScheduleStatus
    schedule_message: str

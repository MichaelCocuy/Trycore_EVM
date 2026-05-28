from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.evm import EvmSchema


class ActivityCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    bac: Decimal = Field(..., ge=Decimal(0))
    planned_percent: Decimal = Field(..., ge=Decimal(0), le=Decimal(1))
    actual_percent: Decimal = Field(..., ge=Decimal(0), le=Decimal(1))
    actual_cost: Decimal = Field(..., ge=Decimal(0))


class ActivityUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=160)
    bac: Decimal | None = Field(None, ge=Decimal(0))
    planned_percent: Decimal | None = Field(None, ge=Decimal(0), le=Decimal(1))
    actual_percent: Decimal | None = Field(None, ge=Decimal(0), le=Decimal(1))
    actual_cost: Decimal | None = Field(None, ge=Decimal(0))


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    name: str
    bac: Decimal
    planned_percent: Decimal
    actual_percent: Decimal
    actual_cost: Decimal
    created_at: datetime
    updated_at: datetime
    evm: EvmSchema

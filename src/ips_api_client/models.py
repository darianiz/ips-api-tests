from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StrictAPIModel(BaseModel):
    """Базовая модель для строгой проверки контракта по Swagger."""

    model_config = ConfigDict(extra="forbid")


class ValidationErrorItem(StrictAPIModel):
    loc: list[str | int]
    msg: str
    type: str
    input: Any = None
    ctx: dict[str, Any] | None = None


class ValidationErrorResponse(StrictAPIModel):
    detail: list[ValidationErrorItem]


class PumpStatusResponse(StrictAPIModel):
    is_on: bool
    current_glucose_value: float | int | None = None
    glucose_level: str
    alert_level: str
    bolus_status: str
    basal_speed_pc: float | int
    manual_action_required: bool
    message: str
    action_message: str
    alerts_count: int = Field(ge=0)


class AlertItem(StrictAPIModel):
    level: str
    level_str: str
    message: str
    action_message: str
    timestamp: datetime


class PumpActionResponse(StrictAPIModel):
    status: str
    message: str

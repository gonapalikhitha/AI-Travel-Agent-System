"""Booking schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class BookingCreateRequest(BaseModel):
    trip_id: int = Field(..., ge=1)
    booking_type: Literal["hotel", "transport"]
    item_id: str = Field(..., min_length=2, max_length=64)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    trip_id: int
    booking_type: str
    item_code: str | None = None
    item_name: str
    estimated_amount: float
    status: str
    details: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime
    is_simulated: bool = True


class BookingCancelResponse(BaseModel):
    booking: BookingResponse
    message: str

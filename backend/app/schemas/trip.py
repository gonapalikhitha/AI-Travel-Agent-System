"""Trip and budget schemas."""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_PLACE_PATTERN = re.compile(r"^[A-Za-z\u00C0-\u024F][A-Za-z\u00C0-\u024F\s\-'.,]+$")


def _validate_place(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if len(cleaned) < 2 or not _PLACE_PATTERN.match(cleaned):
        raise ValueError(
            f"{field_name} must be at least 2 characters and contain valid place letters."
        )
    return cleaned


class TripCreate(BaseModel):
    departure_city: str = Field(..., min_length=2, max_length=120)
    destination: str = Field(..., min_length=2, max_length=120)
    start_date: date
    end_date: date
    travellers: int = Field(default=1, ge=1, le=20)
    budget: float = Field(default=0.0, ge=0.0, le=1_000_000.0)
    preferences: list[str] = Field(default_factory=list)
    itinerary: dict[str, Any] | None = None

    @field_validator("departure_city")
    @classmethod
    def check_departure_city(cls, value: str) -> str:
        return _validate_place(value, "Departure city")

    @field_validator("destination")
    @classmethod
    def check_destination(cls, value: str) -> str:
        return _validate_place(value, "Destination")

    @field_validator("preferences")
    @classmethod
    def clean_preferences(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]

    @model_validator(mode="after")
    def validate_dates(self) -> "TripCreate":
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date.")
        return self


class TripUpdate(BaseModel):
    departure_city: str | None = Field(default=None, min_length=2, max_length=120)
    destination: str | None = Field(default=None, min_length=2, max_length=120)
    start_date: date | None = None
    end_date: date | None = None
    travellers: int | None = Field(default=None, ge=1, le=20)
    budget: float | None = Field(default=None, ge=0.0, le=1_000_000.0)
    preferences: list[str] | None = None
    itinerary: dict[str, Any] | None = None

    @field_validator("departure_city")
    @classmethod
    def check_departure_city(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_place(value, "Departure city")

    @field_validator("destination")
    @classmethod
    def check_destination(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_place(value, "Destination")

    @field_validator("preferences")
    @classmethod
    def clean_preferences(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    departure_city: str
    destination: str
    start_date: date
    end_date: date
    travellers: int
    budget: float
    preferences: list[str]
    itinerary: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class BudgetBreakdownResponse(BaseModel):
    trip_id: int
    currency: str = "USD"
    days: int
    nights: int
    travellers: int
    planned_budget: float
    transportation: float
    accommodation: float
    food: float
    activities: float
    total_estimated_expenses: float
    remaining_budget: float
    estimated_cost_per_traveller: float
    booked_transport_total: float
    booked_hotel_total: float
    is_estimated: bool = True
    disclaimer: str

"""AI itinerary and chat schemas."""
from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, Field, model_validator


class ItineraryDay(BaseModel):
    day: int = Field(..., ge=1)
    title: str
    morning: str
    afternoon: str
    evening: str
    places: list[str] = Field(default_factory=list)
    note: str = ""


class ItineraryGenerateRequest(BaseModel):
    trip_id: int | None = None
    departure_city: str = Field(default="", max_length=120)
    destination: str = Field(..., min_length=2, max_length=120)
    start_date: date
    end_date: date
    travellers: int = Field(default=1, ge=1, le=20)
    budget: float = Field(default=0.0, ge=0.0)
    interests: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)
    allow_demo_fallback: bool = True

    @model_validator(mode="after")
    def validate_dates(self) -> "ItineraryGenerateRequest":
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date.")
        return self


class ItineraryEditRequest(BaseModel):
    trip_id: int | None = None
    current_itinerary: dict[str, Any]
    edit_request: str = Field(..., min_length=3, max_length=1000)
    destination: str = Field(..., min_length=2, max_length=120)
    start_date: date
    end_date: date
    travellers: int = Field(default=1, ge=1, le=20)
    budget: float = Field(default=0.0, ge=0.0)
    preferences: list[str] = Field(default_factory=list)
    allow_demo_fallback: bool = True


class ItineraryResponse(BaseModel):
    destination: str
    overview: str
    daily_plan: list[ItineraryDay]
    estimated_total_cost: float
    currency: str
    source: str
    is_estimated: bool = True
    disclaimer: str
    warning: str | None = None


class ChatMessageItem(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1500)
    trip_id: int | None = None
    destination: str = ""
    start_date: str = ""
    end_date: str = ""
    budget: float = 0.0
    preferences: list[str] = Field(default_factory=list)
    itinerary: dict[str, Any] | None = None
    chat_history: list[ChatMessageItem] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    source: str
    is_estimated: bool = True

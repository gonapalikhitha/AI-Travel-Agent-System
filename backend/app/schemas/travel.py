"""Travel search, hotel, and transportation schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field


class TravelSearchRequest(BaseModel):
    budget: float = Field(default=1500.0, ge=100.0, le=100_000.0)
    days: int = Field(default=5, ge=1, le=30)
    interest: str = Field(default="Culture", min_length=2, max_length=60)
    travel_month: str = Field(default="October", min_length=3, max_length=20)
    departure_city: str = Field(default="", max_length=120)


class DestinationRecommendation(BaseModel):
    destination: str
    country: str
    image_url: str
    trip_score: int
    estimated_cost_usd: float
    budget_fit: int
    weather_fit: int
    activity_fit: int
    comfort_fit: int
    highlights: list[str]
    is_estimated: bool = True


class TravelSearchResponse(BaseModel):
    primary_recommendation: DestinationRecommendation
    alternatives: list[DestinationRecommendation]
    disclaimer: str


class HotelOption(BaseModel):
    id: str
    destination: str
    name: str
    price_per_night: float
    rating: float
    location: str
    amenities: list[str]
    image_url: str
    is_simulated: bool = True


class HotelListResponse(BaseModel):
    destination: str
    hotels: list[HotelOption]
    is_simulated: bool = True
    disclaimer: str


class TransportOption(BaseModel):
    id: str
    departure_city: str
    destination: str
    type: str
    provider: str
    price_per_traveler: float
    total_price: float
    departure_time: str
    arrival_time: str
    duration: str
    is_simulated: bool = True


class LocalTransportOption(BaseModel):
    id: str
    type: str
    name: str
    price_range: str
    description: str
    recommended: bool = False


class TransportListResponse(BaseModel):
    departure_city: str
    destination: str
    travellers: int
    options: list[TransportOption]
    local_transport: list[LocalTransportOption]
    is_simulated: bool = True
    disclaimer: str

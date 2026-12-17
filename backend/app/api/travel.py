"""Travel search, hotel options, and transportation options API routes."""
from __future__ import annotations

from fastapi import APIRouter, Query

from app.schemas.travel import (
    HotelListResponse,
    TransportListResponse,
    TravelSearchRequest,
    TravelSearchResponse,
)
from app.services.travel_service import (
    get_hotels_for_destination,
    get_transport_for_route,
    search_destinations,
)

router = APIRouter(prefix="/api/travel", tags=["Travel Options"])


@router.post("/search", response_model=TravelSearchResponse)
def search_travel_endpoint(payload: TravelSearchRequest) -> TravelSearchResponse:
    return search_destinations(payload)


@router.get("/hotels", response_model=HotelListResponse)
def list_hotels_endpoint(
    destination: str = Query(..., min_length=2, max_length=120),
    max_price: float | None = Query(default=None, gt=0),
) -> HotelListResponse:
    return get_hotels_for_destination(destination=destination, max_price=max_price)


@router.get("/transport", response_model=TransportListResponse)
def list_transport_endpoint(
    departure_city: str = Query(..., min_length=2, max_length=120),
    destination: str = Query(..., min_length=2, max_length=120),
    travellers: int = Query(default=1, ge=1, le=20),
) -> TransportListResponse:
    return get_transport_for_route(
        departure_city=departure_city,
        destination=destination,
        travellers=travellers,
    )

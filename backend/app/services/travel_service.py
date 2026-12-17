"""Travel search, hotel, transportation, and server-side catalog verification service."""
from __future__ import annotations

from typing import Any

from app.schemas.travel import (
    DestinationRecommendation,
    HotelListResponse,
    HotelOption,
    LocalTransportOption,
    TransportListResponse,
    TransportOption,
    TravelSearchRequest,
    TravelSearchResponse,
)
from app.services.catalog_data import (
    DESTINATION_FINDER_CATALOG,
    build_hotel_options,
    build_transport_options,
    get_destination_image,
    get_local_transport_for_destination,
)


def search_destinations(request: TravelSearchRequest) -> TravelSearchResponse:
    """Recommend destinations based on budget, duration, interest, and travel month."""
    interest_key = request.interest.strip().title()
    if interest_key not in DESTINATION_FINDER_CATALOG:
        interest_key = "Culture"

    def _to_recommendation(key: str, item: dict[str, Any]) -> DestinationRecommendation:
        estimated = round(min(request.budget * 0.9, item["daily_cost_usd"] * request.days), 2)
        if estimated <= request.budget:
            budget_fit = min(10, max(6, item["budget_fit"]))
        else:
            budget_fit = max(3, item["budget_fit"] - 3)
        return DestinationRecommendation(
            destination=item["destination"],
            country=item["country"],
            image_url=get_destination_image(item["destination"]),
            trip_score=item["trip_score"],
            estimated_cost_usd=estimated,
            budget_fit=budget_fit,
            weather_fit=item["weather_fit"],
            activity_fit=item["activity_fit"],
            comfort_fit=item["comfort_fit"],
            highlights=list(item["highlights"]),
            is_estimated=True,
        )

    primary = _to_recommendation(interest_key, DESTINATION_FINDER_CATALOG[interest_key])
    alternatives = [
        _to_recommendation(k, v)
        for k, v in DESTINATION_FINDER_CATALOG.items()
        if k != interest_key
    ][:3]

    return TravelSearchResponse(
        primary_recommendation=primary,
        alternatives=alternatives,
        disclaimer=(
            "Destination scores and costs are estimated planning recommendations, "
            "not live availability or verified quotes."
        ),
    )


def get_hotels_for_destination(
    destination: str,
    max_price: float | None = None,
) -> HotelListResponse:
    hotels = [HotelOption(**item, is_simulated=True) for item in build_hotel_options(destination, max_price)]
    return HotelListResponse(
        destination=destination.strip().title(),
        hotels=hotels,
        is_simulated=True,
        disclaimer="Hotel options and nightly rates are simulated demo data, not live hotel inventory.",
    )


def get_transport_for_route(
    departure_city: str,
    destination: str,
    travellers: int = 1,
) -> TransportListResponse:
    options = [
        TransportOption(**item)
        for item in build_transport_options(departure_city, destination, travellers)
    ]
    local = [LocalTransportOption(**item) for item in get_local_transport_for_destination(destination)]
    return TransportListResponse(
        departure_city=departure_city.strip().title(),
        destination=destination.strip().title(),
        travellers=max(1, travellers),
        options=options,
        local_transport=local,
        is_simulated=True,
        disclaimer="Transport schedules and fares are simulated demo estimates, not live carrier bookings.",
    )


def resolve_catalog_booking_item(
    booking_type: str,
    item_id: str,
    destination: str,
    departure_city: str,
    travellers: int,
    nights: int,
) -> dict[str, Any] | None:
    """Resolve and price a booking item strictly on the backend from catalog data."""
    safe_nights = max(1, nights)
    safe_travellers = max(1, travellers)

    if booking_type == "hotel":
        for hotel in build_hotel_options(destination):
            if hotel["id"] == item_id:
                nightly = float(hotel["price_per_night"])
                total = round(nightly * safe_nights, 2)
                return {
                    "item_code": hotel["id"],
                    "item_name": hotel["name"],
                    "estimated_amount": total,
                    "details": {
                        "location": hotel["location"],
                        "rating": hotel["rating"],
                        "price_per_night": nightly,
                        "nights": safe_nights,
                        "amenities": hotel["amenities"],
                        "is_simulated": True,
                    },
                }
        return None

    if booking_type == "transport":
        for option in build_transport_options(departure_city, destination, safe_travellers):
            if option["id"] == item_id:
                return {
                    "item_code": option["id"],
                    "item_name": f"{option['type']} - {option['provider']}",
                    "estimated_amount": float(option["total_price"]),
                    "details": {
                        "type": option["type"],
                        "provider": option["provider"],
                        "departure_city": option["departure_city"],
                        "destination": option["destination"],
                        "departure_time": option["departure_time"],
                        "arrival_time": option["arrival_time"],
                        "duration": option["duration"],
                        "price_per_traveler": option["price_per_traveler"],
                        "travellers": safe_travellers,
                        "is_simulated": True,
                    },
                }
        return None

    return None

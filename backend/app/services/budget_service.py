"""Trip budget calculation service."""
from __future__ import annotations

from app.models.booking import Booking
from app.models.trip import Trip
from app.schemas.trip import BudgetBreakdownResponse


def calculate_trip_budget(trip: Trip, bookings: list[Booking]) -> BudgetBreakdownResponse:
    """Compute estimated expenses, remaining budget, and per-traveller cost."""
    days = max(1, (trip.end_date - trip.start_date).days + 1)
    nights = max(1, (trip.end_date - trip.start_date).days)
    travellers = max(1, int(trip.travellers or 1))
    planned_budget = round(float(trip.budget or 0.0), 2)

    active_bookings = [b for b in bookings if b.status != "cancelled"]
    booked_transport_total = round(
        sum(float(b.estimated_amount) for b in active_bookings if b.booking_type == "transport"),
        2,
    )
    booked_hotel_total = round(
        sum(float(b.estimated_amount) for b in active_bookings if b.booking_type == "hotel"),
        2,
    )

    # Use booked amounts when present; otherwise provide a clear planning estimate.
    transportation = (
        booked_transport_total
        if booked_transport_total > 0
        else round(220.0 * travellers, 2)
    )
    accommodation = (
        booked_hotel_total
        if booked_hotel_total > 0
        else round(130.0 * nights, 2)
    )
    food = round(45.0 * days * travellers, 2)
    activities = round(35.0 * days * travellers, 2)

    total_estimated = round(transportation + accommodation + food + activities, 2)
    remaining_budget = round(planned_budget - total_estimated, 2)
    per_traveller = round(total_estimated / travellers, 2)

    return BudgetBreakdownResponse(
        trip_id=trip.id,
        currency="USD",
        days=days,
        nights=nights,
        travellers=travellers,
        planned_budget=planned_budget,
        transportation=transportation,
        accommodation=accommodation,
        food=food,
        activities=activities,
        total_estimated_expenses=total_estimated,
        remaining_budget=remaining_budget,
        estimated_cost_per_traveller=per_traveller,
        booked_transport_total=booked_transport_total,
        booked_hotel_total=booked_hotel_total,
        is_estimated=True,
        disclaimer=(
            "Budget breakdown combines simulated booking totals with estimated daily food "
            "and activity allowances. Not verified live travel pricing."
        ),
    )

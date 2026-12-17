"""User dashboard analytics API route."""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.booking import Booking
from app.models.trip import Trip
from app.models.user import User

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


class SpendingByDestination(BaseModel):
    destination: str
    amount: float
    booking_count: int


class DashboardSummaryResponse(BaseModel):
    total_trips: int
    upcoming_trips: int
    total_bookings: int
    active_bookings: int
    cancelled_bookings: int
    total_estimated_spent: float
    spending_by_destination: list[SpendingByDestination]


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardSummaryResponse:
    trips = db.query(Trip).filter(Trip.user_id == current_user.id).all()
    bookings = db.query(Booking).filter(Booking.user_id == current_user.id).all()

    today = date.today()
    upcoming_trips = sum(1 for t in trips if t.end_date >= today)
    active_bookings = [b for b in bookings if b.status != "cancelled"]
    cancelled_bookings = [b for b in bookings if b.status == "cancelled"]
    total_spent = round(sum(float(b.estimated_amount) for b in active_bookings), 2)

    trip_dest_map = {t.id: t.destination for t in trips}
    grouped: dict[str, dict[str, float | int]] = {}
    for b in active_bookings:
        dest = trip_dest_map.get(b.trip_id, "Unknown")
        entry = grouped.setdefault(dest, {"amount": 0.0, "booking_count": 0})
        entry["amount"] = round(float(entry["amount"]) + float(b.estimated_amount), 2)
        entry["booking_count"] = int(entry["booking_count"]) + 1

    spending_list = [
        SpendingByDestination(
            destination=dest,
            amount=float(vals["amount"]),
            booking_count=int(vals["booking_count"]),
        )
        for dest, vals in grouped.items()
    ]

    return DashboardSummaryResponse(
        total_trips=len(trips),
        upcoming_trips=upcoming_trips,
        total_bookings=len(bookings),
        active_bookings=len(active_bookings),
        cancelled_bookings=len(cancelled_bookings),
        total_estimated_spent=total_spent,
        spending_by_destination=spending_list,
    )

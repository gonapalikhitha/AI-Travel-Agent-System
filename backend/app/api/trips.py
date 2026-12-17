"""Trip management and budget API routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.schemas.trip import BudgetBreakdownResponse, TripCreate, TripResponse, TripUpdate
from app.services.budget_service import calculate_trip_budget
from app.services.trip_service import (
    create_trip,
    delete_trip,
    get_owned_trip,
    list_user_trips,
    update_trip,
)

router = APIRouter(prefix="/api/trips", tags=["Trips"])


@router.post("", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def create_trip_endpoint(
    payload: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripResponse:
    trip = create_trip(db, current_user, payload)
    return TripResponse.model_validate(trip)


@router.get("", response_model=list[TripResponse])
def list_trips_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[TripResponse]:
    trips = list_user_trips(db, current_user)
    return [TripResponse.model_validate(trip) for trip in trips]


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip_endpoint(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripResponse:
    trip = get_owned_trip(db, current_user, trip_id)
    return TripResponse.model_validate(trip)


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip_endpoint(
    trip_id: int,
    payload: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripResponse:
    trip = update_trip(db, current_user, trip_id, payload)
    return TripResponse.model_validate(trip)


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip_endpoint(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    delete_trip(db, current_user, trip_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{trip_id}/budget", response_model=BudgetBreakdownResponse)
def get_trip_budget_endpoint(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BudgetBreakdownResponse:
    trip = get_owned_trip(db, current_user, trip_id)
    bookings = (
        db.query(Booking)
        .filter(Booking.trip_id == trip.id, Booking.user_id == current_user.id)
        .all()
    )
    return calculate_trip_budget(trip, bookings)

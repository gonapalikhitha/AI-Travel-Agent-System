"""Booking management API routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.booking import BookingCancelResponse, BookingCreateRequest, BookingResponse
from app.services.booking_service import (
    cancel_booking,
    create_booking,
    get_owned_booking,
    list_user_bookings,
)

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking_endpoint(
    payload: BookingCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    booking = create_booking(db, current_user, payload)
    return BookingResponse.model_validate(booking)


@router.get("", response_model=list[BookingResponse])
def list_bookings_endpoint(
    trip_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[BookingResponse]:
    bookings = list_user_bookings(db, current_user, trip_id=trip_id)
    return [BookingResponse.model_validate(booking) for booking in bookings]


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking_endpoint(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    booking = get_owned_booking(db, current_user, booking_id)
    return BookingResponse.model_validate(booking)


@router.post("/{booking_id}/cancel", response_model=BookingCancelResponse)
def cancel_booking_endpoint(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingCancelResponse:
    booking = cancel_booking(db, current_user, booking_id)
    return BookingCancelResponse(
        booking=BookingResponse.model_validate(booking),
        message="Simulated booking cancelled successfully.",
    )

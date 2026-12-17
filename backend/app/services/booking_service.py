"""Booking management service with server-side price validation and ownership checks."""
from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.user import User
from app.schemas.booking import BookingCreateRequest
from app.services.travel_service import resolve_catalog_booking_item
from app.services.trip_service import get_owned_trip


def create_booking(db: Session, user: User, data: BookingCreateRequest) -> Booking:
    trip = get_owned_trip(db, user, data.trip_id)
    nights = max(1, (trip.end_date - trip.start_date).days)

    resolved = resolve_catalog_booking_item(
        booking_type=data.booking_type,
        item_id=data.item_id,
        destination=trip.destination,
        departure_city=trip.departure_city,
        travellers=trip.travellers,
        nights=nights,
    )
    if resolved is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected booking item was not found in the catalog for this trip.",
        )

    duplicate = (
        db.query(Booking)
        .filter(
            Booking.user_id == user.id,
            Booking.trip_id == trip.id,
            Booking.booking_type == data.booking_type,
            Booking.item_code == resolved["item_code"],
            Booking.status == "confirmed",
        )
        .first()
    )
    if duplicate is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"'{resolved['item_name']}' is already booked for this trip.",
        )

    booking = Booking(
        user_id=user.id,
        trip_id=trip.id,
        booking_type=data.booking_type,
        item_code=resolved["item_code"],
        item_name=resolved["item_name"],
        estimated_amount=resolved["estimated_amount"],
        status="confirmed",
        details=resolved["details"],
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def list_user_bookings(
    db: Session,
    user: User,
    trip_id: int | None = None,
) -> list[Booking]:
    query = db.query(Booking).filter(Booking.user_id == user.id)
    if trip_id is not None:
        get_owned_trip(db, user, trip_id)
        query = query.filter(Booking.trip_id == trip_id)
    return query.order_by(Booking.created_at.desc()).all()


def get_owned_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )
    if booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this booking.",
        )
    return booking


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = get_owned_booking(db, user, booking_id)
    if booking.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Booking is already cancelled.",
        )
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking

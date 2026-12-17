"""Trip CRUD service with strict user ownership checks."""
from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.trip import Trip
from app.models.user import User
from app.schemas.trip import TripCreate, TripUpdate


def create_trip(db: Session, user: User, data: TripCreate) -> Trip:
    trip = Trip(
        user_id=user.id,
        departure_city=data.departure_city,
        destination=data.destination,
        start_date=data.start_date,
        end_date=data.end_date,
        travellers=data.travellers,
        budget=data.budget,
        preferences=data.preferences,
        itinerary=data.itinerary,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


def list_user_trips(db: Session, user: User) -> list[Trip]:
    return (
        db.query(Trip)
        .filter(Trip.user_id == user.id)
        .order_by(Trip.created_at.desc())
        .all()
    )


def get_owned_trip(db: Session, user: User, trip_id: int) -> Trip:
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if trip is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found.",
        )
    if trip.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this trip.",
        )
    return trip


def update_trip(db: Session, user: User, trip_id: int, data: TripUpdate) -> Trip:
    trip = get_owned_trip(db, user, trip_id)
    updates = data.model_dump(exclude_unset=True)

    new_start = updates.get("start_date", trip.start_date)
    new_end = updates.get("end_date", trip.end_date)
    if new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    for field, value in updates.items():
        setattr(trip, field, value)

    db.commit()
    db.refresh(trip)
    return trip


def delete_trip(db: Session, user: User, trip_id: int) -> None:
    trip = get_owned_trip(db, user, trip_id)
    db.delete(trip)
    db.commit()

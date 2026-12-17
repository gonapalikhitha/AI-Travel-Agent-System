"""AI itinerary generation and assistant API routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.ai import (
    ChatRequest,
    ChatResponse,
    ItineraryEditRequest,
    ItineraryGenerateRequest,
    ItineraryResponse,
)
from app.services.ai_service import (
    AIServiceError,
    chatbot_reply,
    edit_itinerary,
    generate_itinerary,
)
from app.services.trip_service import get_owned_trip

router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.post("/itinerary", response_model=ItineraryResponse)
def generate_itinerary_endpoint(
    payload: ItineraryGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ItineraryResponse:
    trip = None
    if payload.trip_id is not None:
        trip = get_owned_trip(db, current_user, payload.trip_id)

    combined_prefs = list(dict.fromkeys([*payload.preferences, *payload.interests]))
    try:
        result = generate_itinerary(
            destination=payload.destination,
            start_date=payload.start_date,
            end_date=payload.end_date,
            travellers=payload.travellers,
            budget=payload.budget,
            preferences=combined_prefs,
            allow_demo_fallback=payload.allow_demo_fallback,
        )
    except AIServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    if trip is not None:
        trip.itinerary = result
        db.commit()

    return ItineraryResponse(**result)


@router.post("/itinerary/edit", response_model=ItineraryResponse)
def edit_itinerary_endpoint(
    payload: ItineraryEditRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ItineraryResponse:
    trip = None
    if payload.trip_id is not None:
        trip = get_owned_trip(db, current_user, payload.trip_id)

    try:
        result = edit_itinerary(
            current_itinerary=payload.current_itinerary,
            edit_request=payload.edit_request,
            destination=payload.destination,
            start_date=payload.start_date,
            end_date=payload.end_date,
            travellers=payload.travellers,
            budget=payload.budget,
            preferences=payload.preferences,
            allow_demo_fallback=payload.allow_demo_fallback,
        )
    except AIServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    if trip is not None:
        trip.itinerary = result
        db.commit()

    return ItineraryResponse(**result)


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChatResponse:
    itinerary = payload.itinerary
    destination = payload.destination
    if payload.trip_id is not None:
        trip = get_owned_trip(db, current_user, payload.trip_id)
        destination = destination or trip.destination
        itinerary = itinerary or trip.itinerary

    reply, source = chatbot_reply(
        message=payload.message,
        destination=destination,
        start_date=payload.start_date,
        end_date=payload.end_date,
        budget=payload.budget,
        preferences=payload.preferences,
        itinerary=itinerary,
        chat_history=[item.model_dump() for item in payload.chat_history],
    )
    return ChatResponse(reply=reply, source=source, is_estimated=True)

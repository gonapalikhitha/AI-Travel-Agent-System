"""AI itinerary generation, editing, and travel assistant service."""
from __future__ import annotations

import json
import logging
from datetime import date, datetime
from typing import Any

from app.config import get_settings
from app.services.catalog_data import get_currency_for_destination, get_default_places

try:
    from openai import APIConnectionError, APIError, APITimeoutError, AuthenticationError, OpenAI
except ImportError:  # pragma: no cover - fallback when openai is not installed
    OpenAI = None  # type: ignore[assignment]
    APIConnectionError = APIError = APITimeoutError = AuthenticationError = Exception  # type: ignore[misc,assignment]

logger = logging.getLogger(__name__)

_DISCLAIMER = (
    "Generated itineraries and cost figures are AI-estimated planning suggestions "
    "and do not represent verified live pricing or confirmed availability."
)


class AIServiceError(Exception):
    """Raised when OpenAI integration fails and demo fallback is disabled."""

    def __init__(self, message: str, status_code: int = 503) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _coerce_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value).date()
    return date.today()


def _trip_day_count(start_value: Any, end_value: Any) -> int:
    start = _coerce_date(start_value)
    end = _coerce_date(end_value)
    return max(1, (end - start).days + 1)


def _build_demo_itinerary(
    destination: str,
    start_date: Any,
    end_date: Any,
    travellers: int,
    budget: float,
    preferences: list[str],
    warning: str | None = None,
) -> dict[str, Any]:
    clean_dest = destination.strip() or "Your Destination"
    days = _trip_day_count(start_date, end_date)
    safe_travellers = max(1, int(travellers or 1))
    places = get_default_places(clean_dest)
    daily_plan: list[dict[str, Any]] = []

    for day in range(1, days + 1):
        morning_place = places[(day - 1) % len(places)]
        afternoon_place = places[day % len(places)]
        evening_place = places[(day + 1) % len(places)]
        pref_note = (
            f"Prioritize {', '.join(preferences[:2])} experiences."
            if preferences
            else "Keep activities balanced between sightseeing and rest."
        )
        daily_plan.append(
            {
                "day": day,
                "title": f"Day {day} in {clean_dest.title()}",
                "morning": f"Visit {morning_place} and enjoy an early walking tour.",
                "afternoon": f"Explore {afternoon_place} with local lunch options nearby.",
                "evening": f"Unwind around {evening_place} and sample regional dinner spots.",
                "places": [morning_place, afternoon_place, evening_place],
                "note": pref_note,
            }
        )

    currency, base_daily = get_currency_for_destination(clean_dest)
    estimated_total_cost = round(float(days * safe_travellers * base_daily), 2)
    if budget > 0 and currency == "USD":
        estimated_total_cost = round(min(float(budget), estimated_total_cost), 2)

    return {
        "destination": clean_dest.title(),
        "overview": (
            f"{days}-day demo itinerary for {clean_dest.title()} tailored for "
            f"{safe_travellers} traveller(s)."
        ),
        "daily_plan": daily_plan,
        "estimated_total_cost": estimated_total_cost,
        "currency": currency,
        "source": "demo_fallback",
        "is_estimated": True,
        "disclaimer": _DISCLAIMER,
        "warning": warning,
    }


def _sanitize_itinerary(
    raw: dict[str, Any],
    destination: str,
    start_date: Any,
    end_date: Any,
    travellers: int,
    budget: float,
    preferences: list[str],
    source: str = "openai",
    warning: str | None = None,
) -> dict[str, Any]:
    if not isinstance(raw, dict) or not raw:
        return _build_demo_itinerary(
            destination, start_date, end_date, travellers, budget, preferences, warning=warning
        )

    daily_plan_raw = raw.get("daily_plan")
    if not isinstance(daily_plan_raw, list) or not daily_plan_raw:
        return _build_demo_itinerary(
            destination,
            start_date,
            end_date,
            travellers,
            budget,
            preferences,
            warning=warning or "AI response lacked a daily plan; using demo itinerary instead.",
        )

    clean_dest = str(raw.get("destination") or destination or "Unknown").strip().title()
    overview = str(raw.get("overview") or f"Itinerary for {clean_dest}.").strip()
    normalized_days: list[dict[str, Any]] = []

    for idx, item in enumerate(daily_plan_raw, start=1):
        if not isinstance(item, dict):
            continue
        places = item.get("places", [])
        if not isinstance(places, list):
            places = []
        normalized_days.append(
            {
                "day": int(item.get("day", idx) or idx),
                "title": str(item.get("title") or f"Day {idx} in {clean_dest}"),
                "morning": str(item.get("morning") or "Morning exploration."),
                "afternoon": str(item.get("afternoon") or "Afternoon sightseeing."),
                "evening": str(item.get("evening") or "Evening dining and rest."),
                "places": [str(p).strip() for p in places if str(p).strip()],
                "note": str(item.get("note") or ""),
            }
        )

    if not normalized_days:
        return _build_demo_itinerary(
            destination, start_date, end_date, travellers, budget, preferences, warning=warning
        )

    try:
        estimated_cost = float(raw.get("estimated_total_cost", 0))
        if estimated_cost <= 0:
            raise ValueError("non-positive cost")
    except (TypeError, ValueError):
        estimated_cost = _build_demo_itinerary(
            destination, start_date, end_date, travellers, budget, preferences
        )["estimated_total_cost"]

    raw_currency = str(raw.get("currency") or "").strip().upper()
    if not raw_currency:
        raw_currency, _ = get_currency_for_destination(destination)

    return {
        "destination": clean_dest,
        "overview": overview,
        "daily_plan": normalized_days,
        "estimated_total_cost": round(estimated_cost, 2),
        "currency": raw_currency,
        "source": source,
        "is_estimated": True,
        "disclaimer": _DISCLAIMER,
        "warning": warning,
    }


def _call_openai_json(messages: list[dict[str, str]]) -> tuple[dict[str, Any] | None, str | None]:
    settings = get_settings()
    if not settings.openai_api_key:
        return None, "OpenAI API key is not configured. Running in explicitly labeled demo mode."
    if OpenAI is None:
        return None, "OpenAI SDK is not installed. Running in explicitly labeled demo mode."

    try:
        client = OpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_timeout_seconds,
        )
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        content = (response.choices[0].message.content or "").strip()
        parsed = json.loads(content or "{}")
        if not isinstance(parsed, dict):
            return None, "OpenAI returned a non-object JSON payload."
        return parsed, None
    except AuthenticationError:
        logger.warning("OpenAI authentication failed.")
        return None, "OpenAI authentication failed. Check OPENAI_API_KEY configuration."
    except APITimeoutError:
        logger.warning("OpenAI request timed out.")
        return None, "OpenAI request timed out. Please try again or use demo mode."
    except (APIConnectionError, APIError, json.JSONDecodeError) as exc:
        logger.warning("OpenAI API error: %s", type(exc).__name__)
        return None, f"OpenAI service error ({type(exc).__name__})."
    except Exception as exc:
        logger.warning("Unexpected AI error: %s", type(exc).__name__)
        return None, "Unexpected error communicating with AI provider."


def generate_itinerary(
    destination: str,
    start_date: Any,
    end_date: Any,
    travellers: int = 1,
    budget: float = 0.0,
    preferences: list[str] | None = None,
    allow_demo_fallback: bool = True,
) -> dict[str, Any]:
    prefs = preferences or []
    prompt_payload = {
        "destination": destination,
        "start_date": str(start_date),
        "end_date": str(end_date),
        "travellers": travellers,
        "budget_usd": budget,
        "preferences": prefs,
    }
    messages = [
        {
            "role": "system",
            "content": (
                "You are a travel planner. Return valid JSON only with keys: "
                "destination, overview, daily_plan, estimated_total_cost, currency. "
                "Do not claim live prices or real-time booking availability. "
                "daily_plan must be a list of day objects with keys: "
                "day, title, morning, afternoon, evening, places, note."
            ),
        },
        {
            "role": "user",
            "content": f"Create a structured day-by-day itinerary for: {json.dumps(prompt_payload)}",
        },
    ]

    raw, error_msg = _call_openai_json(messages)
    if raw is None:
        if not allow_demo_fallback:
            raise AIServiceError(error_msg or "AI itinerary service unavailable.")
        return _build_demo_itinerary(
            destination,
            start_date,
            end_date,
            travellers,
            budget,
            prefs,
            warning=error_msg,
        )

    return _sanitize_itinerary(
        raw,
        destination,
        start_date,
        end_date,
        travellers,
        budget,
        prefs,
        source="openai",
    )


def edit_itinerary(
    current_itinerary: dict[str, Any],
    edit_request: str,
    destination: str,
    start_date: Any,
    end_date: Any,
    travellers: int = 1,
    budget: float = 0.0,
    preferences: list[str] | None = None,
    allow_demo_fallback: bool = True,
) -> dict[str, Any]:
    prefs = preferences or []
    messages = [
        {
            "role": "system",
            "content": (
                "You update travel itineraries. Preserve JSON structure with keys: "
                "destination, overview, daily_plan, estimated_total_cost, currency."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Update this itinerary per user request.\n"
                f"Request: {edit_request}\n"
                f"Current itinerary: {json.dumps(current_itinerary)}"
            ),
        },
    ]

    raw, error_msg = _call_openai_json(messages)
    if raw is None:
        if not allow_demo_fallback:
            raise AIServiceError(error_msg or "AI itinerary edit service unavailable.")
        fallback = _sanitize_itinerary(
            current_itinerary,
            destination,
            start_date,
            end_date,
            travellers,
            budget,
            prefs,
            source="demo_fallback",
            warning=error_msg,
        )
        fallback["overview"] = f"{fallback['overview']} (Updated: {edit_request.strip()})"
        if fallback["daily_plan"]:
            fallback["daily_plan"][0]["note"] = f"User adjustment: {edit_request.strip()}"
        return fallback

    return _sanitize_itinerary(
        raw,
        destination,
        start_date,
        end_date,
        travellers,
        budget,
        prefs,
        source="openai",
    )


def chatbot_reply(
    message: str,
    destination: str = "",
    start_date: str = "",
    end_date: str = "",
    budget: float = 0.0,
    preferences: list[str] | None = None,
    itinerary: dict[str, Any] | None = None,
    chat_history: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    settings = get_settings()
    if not settings.openai_api_key or OpenAI is None:
        return _fallback_chat_reply(message, destination, itinerary), "demo_fallback"

    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are a concise, practical AI travel assistant. "
                "Clarify when figures are estimates and never invent live vendor availability."
            ),
        },
        {
            "role": "system",
            "content": json.dumps(
                {
                    "destination": destination,
                    "dates": [start_date, end_date],
                    "budget_usd": budget,
                    "preferences": preferences or [],
                    "has_itinerary": bool(itinerary),
                }
            ),
        },
    ]
    for item in (chat_history or [])[-6:]:
        role = item.get("role", "")
        content = item.get("content", "")
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": message})

    try:
        client = OpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_timeout_seconds,
        )
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=0.4,
        )
        reply = (response.choices[0].message.content or "").strip()
        if reply:
            return reply, "openai"
    except Exception as exc:
        logger.warning("Chatbot OpenAI error: %s", type(exc).__name__)

    return _fallback_chat_reply(message, destination, itinerary), "demo_fallback"


def _fallback_chat_reply(
    message: str,
    destination: str,
    itinerary: dict[str, Any] | None,
) -> str:
    lower = message.lower()
    place = destination.strip().title() or "your destination"
    if "budget" in lower:
        return (
            f"Demo tip for {place}: compare train/bus options against flights, "
            "stay near public transit, and group paid attractions into fewer days."
        )
    if "food" in lower:
        return (
            f"Demo tip for {place}: combine one local market meal with one sit-down "
            "regional restaurant per day to balance cost and variety."
        )
    if "itinerary" in lower and itinerary and itinerary.get("daily_plan"):
        first_day = itinerary["daily_plan"][0]
        return f"Your saved plan starts with: {first_day.get('morning', 'morning exploration')}."
    return (
        f"Demo assistant note for {place}: allow buffer time between attractions "
        "and confirm opening hours directly with local venues."
    )

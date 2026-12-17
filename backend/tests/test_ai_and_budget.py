"""AI itinerary generation (missing key, mocked failures, mocked success) and budget tests."""
from __future__ import annotations

import json
from types import SimpleNamespace

from app.config import get_settings
from app.services import ai_service
from tests.conftest import register_and_get_headers


def test_budget_calculation_with_and_without_bookings(client):
    headers = register_and_get_headers(client, email="budget@example.com")

    trip_res = client.post(
        "/api/trips",
        headers=headers,
        json={
            "departure_city": "Mumbai",
            "destination": "Goa",
            "start_date": "2027-08-01",
            "end_date": "2027-08-04",
            "travellers": 2,
            "budget": 2000.0,
        },
    )
    trip_id = trip_res.json()["id"]

    # Before bookings: uses estimated baseline for transport & accommodation
    b1 = client.get(f"/api/trips/{trip_id}/budget", headers=headers).json()
    assert b1["days"] == 4
    assert b1["nights"] == 3
    assert b1["booked_hotel_total"] == 0.0
    assert b1["booked_transport_total"] == 0.0
    assert b1["is_estimated"] is True
    assert b1["total_estimated_expenses"] > 0

    # Add simulated hotel (HT-GOA-001 = $95/night * 3 nights = $285)
    # and transport (TR-GOA-001 = $95/traveller * 2 = $190)
    assert (
        client.post(
            "/api/bookings",
            headers=headers,
            json={"trip_id": trip_id, "booking_type": "hotel", "item_id": "HT-GOA-001"},
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/bookings",
            headers=headers,
            json={"trip_id": trip_id, "booking_type": "transport", "item_id": "TR-GOA-001"},
        ).status_code
        == 201
    )

    b2 = client.get(f"/api/trips/{trip_id}/budget", headers=headers).json()
    assert b2["accommodation"] == 285.0
    assert b2["transportation"] == 190.0
    assert b2["food"] == 360.0  # 45 * 4 days * 2 travellers
    assert b2["activities"] == 280.0  # 35 * 4 days * 2 travellers
    assert b2["total_estimated_expenses"] == 1115.0
    assert b2["remaining_budget"] == 885.0
    assert b2["estimated_cost_per_traveller"] == 557.5


def test_ai_missing_configuration_fallback_and_strict_error(client, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    get_settings.cache_clear()
    headers = register_and_get_headers(client, email="aiconfig@example.com")

    payload = {
        "destination": "Paris",
        "start_date": "2027-09-01",
        "end_date": "2027-09-03",
        "travellers": 2,
        "budget": 1500.0,
        "preferences": ["Culture"],
        "allow_demo_fallback": True,
    }
    demo_res = client.post("/api/ai/itinerary", headers=headers, json=payload)
    assert demo_res.status_code == 200
    body = demo_res.json()
    assert body["source"] == "demo_fallback"
    assert body["is_estimated"] is True
    assert len(body["daily_plan"]) == 3
    assert "not configured" in (body["warning"] or "").lower()

    payload["allow_demo_fallback"] = False
    strict_res = client.post("/api/ai/itinerary", headers=headers, json=payload)
    assert strict_res.status_code == 503


def test_ai_provider_failure_and_mocked_success(client, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-mock-key")
    get_settings.cache_clear()
    headers = register_and_get_headers(client, email="aimock@example.com")

    class FailingClient:
        def __init__(self, *args, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self._raise_timeout)
            )

        def _raise_timeout(self, *args, **kwargs):
            raise TimeoutError("simulated timeout")

    monkeypatch.setattr(ai_service, "OpenAI", FailingClient)

    strict_fail = client.post(
        "/api/ai/itinerary",
        headers=headers,
        json={
            "destination": "Tokyo",
            "start_date": "2027-10-01",
            "end_date": "2027-10-02",
            "travellers": 1,
            "budget": 1000.0,
            "allow_demo_fallback": False,
        },
    )
    assert strict_fail.status_code == 503

    class SucceedingClient:
        def __init__(self, *args, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self._return_plan)
            )

        def _return_plan(self, *args, **kwargs):
            content = json.dumps(
                {
                    "destination": "Tokyo",
                    "overview": "2-day mocked AI Tokyo trip.",
                    "daily_plan": [
                        {
                            "day": 1,
                            "title": "Asakusa & Skytree",
                            "morning": "Visit Senso-ji Temple.",
                            "afternoon": "Walk Sumida riverside.",
                            "evening": "View Tokyo Skytree.",
                            "places": ["Senso-ji Temple", "Tokyo Skytree"],
                            "note": "Start early.",
                        }
                    ],
                    "estimated_total_cost": 420.0,
                    "currency": "USD",
                }
            )
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
            )

    monkeypatch.setattr(ai_service, "OpenAI", SucceedingClient)
    ok_res = client.post(
        "/api/ai/itinerary",
        headers=headers,
        json={
            "destination": "Tokyo",
            "start_date": "2027-10-01",
            "end_date": "2027-10-02",
            "travellers": 1,
            "budget": 1000.0,
            "allow_demo_fallback": False,
        },
    )
    assert ok_res.status_code == 200
    assert ok_res.json()["source"] == "openai"
    assert ok_res.json()["daily_plan"][0]["title"] == "Asakusa & Skytree"

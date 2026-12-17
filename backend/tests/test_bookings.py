"""Booking creation, cancellation, validation, and ownership tests."""
from __future__ import annotations

from tests.conftest import register_and_get_headers


def _create_sample_trip(client, headers, destination: str = "Paris") -> int:
    res = client.post(
        "/api/trips",
        headers=headers,
        json={
            "departure_city": "London",
            "destination": destination,
            "start_date": "2027-07-01",
            "end_date": "2027-07-04",
            "travellers": 2,
            "budget": 3000.0,
        },
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_booking_creation_server_pricing_duplicate_and_cancel(client):
    headers = register_and_get_headers(client, email="booker@example.com")
    trip_id = _create_sample_trip(client, headers, "Paris")

    # 3 nights * $180/night for HT-PAR-001 = $540.00 computed server-side
    create_res = client.post(
        "/api/bookings",
        headers=headers,
        json={"trip_id": trip_id, "booking_type": "hotel", "item_id": "HT-PAR-001"},
    )
    assert create_res.status_code == 201
    booking = create_res.json()
    assert booking["item_name"] == "Seine View Hotel"
    assert booking["estimated_amount"] == 540.0
    assert booking["status"] == "confirmed"

    # Duplicate active booking should fail with 409 Conflict
    dup_res = client.post(
        "/api/bookings",
        headers=headers,
        json={"trip_id": trip_id, "booking_type": "hotel", "item_id": "HT-PAR-001"},
    )
    assert dup_res.status_code == 409

    # Invalid catalog item should fail with 400 Bad Request
    bad_item = client.post(
        "/api/bookings",
        headers=headers,
        json={"trip_id": trip_id, "booking_type": "hotel", "item_id": "HT-UNKNOWN-999"},
    )
    assert bad_item.status_code == 400

    # Cancel booking
    booking_id = booking["id"]
    cancel_res = client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)
    assert cancel_res.status_code == 200
    assert cancel_res.json()["booking"]["status"] == "cancelled"

    # Cancelling again returns 409
    cancel_again = client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)
    assert cancel_again.status_code == 409

    # Dashboard summary reflects cancelled booking
    dash_res = client.get("/api/dashboard/summary", headers=headers)
    assert dash_res.status_code == 200
    dash = dash_res.json()
    assert dash["total_bookings"] == 1
    assert dash["cancelled_bookings"] == 1
    assert dash["active_bookings"] == 0
    assert dash["total_estimated_spent"] == 0.0


def test_unauthorized_booking_access_blocked(client):
    user_a = register_and_get_headers(client, email="usera@example.com")
    user_b = register_and_get_headers(client, email="userb@example.com")

    trip_id = _create_sample_trip(client, user_a, "Tokyo")

    # User B cannot book onto User A's trip
    forged_book = client.post(
        "/api/bookings",
        headers=user_b,
        json={"trip_id": trip_id, "booking_type": "transport", "item_id": "TR-TOK-002"},
    )
    assert forged_book.status_code == 403

    # User A creates booking; User B cannot view or cancel it
    booking_res = client.post(
        "/api/bookings",
        headers=user_a,
        json={"trip_id": trip_id, "booking_type": "transport", "item_id": "TR-TOK-002"},
    )
    assert booking_res.status_code == 201
    booking_id = booking_res.json()["id"]
    assert booking_res.json()["estimated_amount"] == 480.0  # 2 travellers * 240

    assert client.get(f"/api/bookings/{booking_id}", headers=user_b).status_code == 403
    assert client.post(f"/api/bookings/{booking_id}/cancel", headers=user_b).status_code == 403

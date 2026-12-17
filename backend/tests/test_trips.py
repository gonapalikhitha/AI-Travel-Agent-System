"""Trip CRUD, input validation, and authorization tests."""
from __future__ import annotations

from tests.conftest import register_and_get_headers


def test_trip_crud_lifecycle(client):
    headers = register_and_get_headers(client, email="trips@example.com")

    create_res = client.post(
        "/api/trips",
        headers=headers,
        json={
            "departure_city": "Hyderabad",
            "destination": "Paris",
            "start_date": "2027-05-01",
            "end_date": "2027-05-05",
            "travellers": 2,
            "budget": 2500.0,
            "preferences": ["Culture", "Food"],
        },
    )
    assert create_res.status_code == 201
    trip = create_res.json()
    trip_id = trip["id"]
    assert trip["destination"] == "Paris"
    assert trip["travellers"] == 2

    list_res = client.get("/api/trips", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    get_res = client.get(f"/api/trips/{trip_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["departure_city"] == "Hyderabad"

    update_res = client.put(
        f"/api/trips/{trip_id}",
        headers=headers,
        json={"destination": "Rome", "travellers": 3, "budget": 3000.0},
    )
    assert update_res.status_code == 200
    assert update_res.json()["destination"] == "Rome"
    assert update_res.json()["travellers"] == 3

    delete_res = client.delete(f"/api/trips/{trip_id}", headers=headers)
    assert delete_res.status_code == 204

    after_del = client.get(f"/api/trips/{trip_id}", headers=headers)
    assert after_del.status_code == 404


def test_unauthorized_trip_access_blocked(client):
    owner_headers = register_and_get_headers(client, email="owner@example.com")
    other_headers = register_and_get_headers(client, email="other@example.com")

    create_res = client.post(
        "/api/trips",
        headers=owner_headers,
        json={
            "departure_city": "London",
            "destination": "Tokyo",
            "start_date": "2027-06-10",
            "end_date": "2027-06-15",
            "travellers": 1,
            "budget": 2000.0,
        },
    )
    trip_id = create_res.json()["id"]

    assert client.get(f"/api/trips/{trip_id}", headers=other_headers).status_code == 403
    assert (
        client.put(
            f"/api/trips/{trip_id}",
            headers=other_headers,
            json={"budget": 9999.0},
        ).status_code
        == 403
    )
    assert client.delete(f"/api/trips/{trip_id}", headers=other_headers).status_code == 403
    assert client.get(f"/api/trips/{trip_id}/budget", headers=other_headers).status_code == 403


def test_invalid_trip_inputs_rejected(client):
    headers = register_and_get_headers(client, email="invalidtrip@example.com")

    bad_dates = client.post(
        "/api/trips",
        headers=headers,
        json={
            "departure_city": "Hyderabad",
            "destination": "Paris",
            "start_date": "2027-05-10",
            "end_date": "2027-05-05",
            "travellers": 1,
            "budget": 1000.0,
        },
    )
    assert bad_dates.status_code == 422

    bad_travellers = client.post(
        "/api/trips",
        headers=headers,
        json={
            "departure_city": "Hyderabad",
            "destination": "Paris",
            "start_date": "2027-05-01",
            "end_date": "2027-05-05",
            "travellers": 0,
            "budget": 1000.0,
        },
    )
    assert bad_travellers.status_code == 422

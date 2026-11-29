"""API contract, validation and edge-case tests."""

from fastapi.testclient import TestClient


def test_validate_valid_stay(client: TestClient, valid_request: dict[str, object]) -> None:
    response = client.post("/reservations/validate", json=valid_request)
    assert response.status_code == 200
    assert response.json() == {
        "valid": True, "nights": 3, "room_type": "standard", "guests": 2
    }


def test_quote_standard_exact_total(client: TestClient, valid_request: dict[str, object]) -> None:
    response = client.post("/reservations/quote", json=valid_request)
    assert response.status_code == 200
    assert response.json()["total_eur"] == "225.00"
    assert response.json()["currency"] == "EUR"


def test_quote_extra_guest_surcharge(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "room_type": "deluxe", "guests": 3}
    response = client.post("/reservations/quote", json=payload)
    assert response.status_code == 200
    assert response.json()["extra_guest_fee_per_night_eur"] == "15.00"
    assert response.json()["total_eur"] == "375.00"


def test_checkout_equal_checkin_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_out": "2030-06-01"}
    response = client.post("/reservations/validate", json=payload)
    assert response.status_code == 422
    assert "after check_in" in response.json()["detail"]


def test_checkout_before_checkin_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_out": "2030-05-31"}
    assert client.post("/reservations/quote", json=payload).status_code == 422


def test_too_many_nights_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_out": "2030-07-02"}
    response = client.post("/reservations/quote", json=payload)
    assert response.status_code == 422
    assert "30 nights" in response.json()["detail"]


def test_room_capacity_enforced(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "guests": 3}
    response = client.post("/reservations/validate", json=payload)
    assert response.status_code == 422
    assert "Too many guests" in response.json()["detail"]


def test_unknown_room_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "room_type": "penthouse"}
    assert client.post("/reservations/quote", json=payload).status_code == 422


def test_negative_guests_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "guests": -1}
    assert client.post("/reservations/validate", json=payload).status_code == 422


def test_string_guests_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "guests": "2"}
    assert client.post("/reservations/quote", json=payload).status_code == 422


def test_invalid_date_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_in": "2030-02-30"}
    assert client.post("/reservations/validate", json=payload).status_code == 422


def test_extra_fields_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "admin": True}
    assert client.post("/reservations/quote", json=payload).status_code == 422


def test_missing_field_rejected(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {k: v for k, v in valid_request.items() if k != "check_out"}
    assert client.post("/reservations/validate", json=payload).status_code == 422


def test_wrong_http_method_rejected(client: TestClient) -> None:
    assert client.get("/reservations/quote").status_code == 405


def test_unrelated_route_not_found(client: TestClient) -> None:
    assert client.get("/not-an-endpoint").status_code == 404


def test_minimum_one_night(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_out": "2030-06-02"}
    response = client.post("/reservations/quote", json=payload)
    assert response.status_code == 200
    assert response.json()["total_eur"] == "75.00"


def test_maximum_thirty_nights(client: TestClient, valid_request: dict[str, object]) -> None:
    payload = {**valid_request, "check_out": "2030-07-01"}
    response = client.post("/reservations/validate", json=payload)
    assert response.status_code == 200
    assert response.json()["nights"] == 30


def test_suite_with_four_guests(client: TestClient, valid_request: dict[str, object]) -> None:
    payload: dict[str, object] = {**valid_request, "room_type": "suite", "guests": 4}
    response = client.post("/reservations/quote", json=payload)
    assert response.status_code == 200
    assert response.json()["total_eur"] == "525.00"

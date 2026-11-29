"""Shared API test client."""

import pytest
from fastapi.testclient import TestClient

from reservation_api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def valid_request() -> dict[str, object]:
    return {
        "check_in": "2030-06-01",
        "check_out": "2030-06-04",
        "guests": 2,
        "room_type": "standard",
    }

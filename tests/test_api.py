import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "api.db"))
    return TestClient(app)


def test_list_rooms(client):
    response = client.get("/api/rooms")
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_create_booking(client):
    room_id = client.get("/api/rooms").json()[0]["id"]
    response = client.post(
        "/api/bookings",
        json={
            "room_id": room_id,
            "title": "Design review",
            "start": "2026-12-09T14:00:00",
            "end": "2026-12-09T15:00:00",
        },
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Design review"


def test_create_booking_unknown_room(client):
    response = client.post(
        "/api/bookings",
        json={
            "room_id": 999,
            "title": "Ghost meeting",
            "start": "2026-12-09T14:00:00",
            "end": "2026-12-09T15:00:00",
        },
    )
    assert response.status_code == 404


def test_index_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Book a room" in response.text


def test_form_booking_redirects_home(client):
    room_id = client.get("/api/rooms").json()[0]["id"]
    response = client.post(
        "/book",
        data={
            "room_id": room_id,
            "title": "Standup",
            "start": "2026-12-09T09:00",
            "end": "2026-12-09T09:15",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

import csv
import io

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


def test_export_bookings_csv_with_no_bookings(client):
    response = client.get("/api/bookings.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == 'attachment; filename="bookings.csv"'
    assert list(csv.reader(io.StringIO(response.text, newline=""))) == [
        ["id", "room", "title", "start", "end"]
    ]


def test_export_bookings_csv_orders_and_quotes_all_bookings(client):
    rooms = client.get("/api/rooms").json()
    later = client.post(
        "/api/bookings",
        json={
            "room_id": rooms[0]["id"],
            "title": 'Review, "design"\nnotes',
            "start": "2026-12-10T14:00:00",
            "end": "2026-12-10T15:00:00",
        },
    ).json()
    earlier = client.post(
        "/api/bookings",
        json={
            "room_id": rooms[1]["id"],
            "title": "Planning",
            "start": "2026-12-09T09:00:00",
            "end": "2026-12-09T10:00:00",
        },
    ).json()
    response = client.get("/api/bookings.csv")
    assert response.status_code == 200
    assert list(csv.reader(io.StringIO(response.text, newline=""))) == [
        ["id", "room", "title", "start", "end"],
        [str(earlier["id"]), rooms[1]["name"], earlier["title"], earlier["start"], earlier["end"]],
        [str(later["id"]), rooms[0]["name"], later["title"], later["start"], later["end"]],
    ]


def test_export_bookings_csv_orders_offsets_and_naive_times_as_utc(client):
    room_id = client.get("/api/rooms").json()[0]["id"]
    starts = [
        "2026-12-10T09:00:00+00:00",
        "2026-12-10T08:30:00",
        "2026-12-10T10:00:00+02:00",
        "2026-12-10T04:30:00-05:00",
        "2026-12-11T00:15:00+02:00",
        "2026-12-10T22:15:00.000001+00:00",
    ]
    bookings = []
    for start in starts:
        response = client.post(
            "/api/bookings",
            json={"room_id": room_id, "title": start, "start": start, "end": start},
        )
        assert response.status_code == 201
        bookings.append(response.json())

    response = client.get("/api/bookings.csv")
    assert response.status_code == 200
    rows = list(csv.reader(io.StringIO(response.text, newline="")))
    assert [row[0] for row in rows[1:]] == [
        str(bookings[i]["id"]) for i in (2, 1, 0, 3, 4, 5)
    ]
    assert [row[3] for row in rows[1:]] == [
        bookings[i]["start"] for i in (2, 1, 0, 3, 4, 5)
    ]


@pytest.mark.parametrize(
    "title",
    ["=1+1", " +1", "-1", "@sum", "\ttext", " \ttext", "\rtext", "\ntext",
     "＝1+1", "＋1", "－1", "＠sum"],
)
def test_export_bookings_csv_neutralizes_spreadsheet_formulas(client, title):
    room_id = client.get("/api/rooms").json()[0]["id"]
    client.post(
        "/api/bookings",
        json={
            "room_id": room_id,
            "title": title,
            "start": "2026-12-09T09:00:00",
            "end": "2026-12-09T10:00:00",
        },
    )
    response = client.get("/api/bookings.csv")
    rows = list(csv.reader(io.StringIO(response.text, newline="")))
    assert rows[1][2] == "'" + title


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
    assert '<a href="/api/bookings.csv" download="bookings.csv">Export CSV</a>' in response.text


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


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ("2026-12-09T10:30:00", "2026-12-09T11:30:00", 409),
        ("2026-12-09T09:00:00", "2026-12-09T12:00:00", 409),
        ("2026-12-09T10:15:00", "2026-12-09T10:45:00", 409),
        ("2026-12-09T09:00:00", "2026-12-09T10:00:00", 201),
        ("2026-12-09T11:00:00", "2026-12-09T12:00:00", 201),
        ("2026-12-09T12:00:00", "2026-12-09T13:00:00", 201),
        ("2026-12-09T12:30:00+02:00", "2026-12-09T13:30:00+02:00", 409),
    ],
)
def test_booking_overlap_and_boundaries(client, start, end, expected):
    rooms = client.get("/api/rooms").json()
    booking = {"room_id": rooms[0]["id"], "title": "Meeting", "start": "2026-12-09T10:00:00", "end": "2026-12-09T11:00:00"}
    assert client.post("/api/bookings", json=booking).status_code == 201
    response = client.post("/api/bookings", json={**booking, "start": start, "end": end})
    assert response.status_code == expected
    if expected == 409:
        assert "already booked" in response.json()["detail"]
        assert "Choose another" in response.json()["detail"]
        assert len(client.get("/api/bookings").json()) == 1
    assert client.post("/api/bookings", json={**booking, "room_id": rooms[1]["id"]}).status_code == 201


def test_free_rooms_endpoint_and_page_show_availability(client):
    rooms = client.get("/api/rooms").json()
    client.post("/api/bookings", json={"room_id": rooms[0]["id"], "title": "Meeting", "start": "2026-12-09T10:00:00", "end": "2026-12-09T11:00:00"})
    params = {"start": "2026-12-09T10:30:00", "end": "2026-12-09T11:30:00"}
    response = client.get("/api/rooms/free", params=params)
    assert response.status_code == 200
    assert response.json() == rooms[1:]
    page = client.get("/", params={"free_start": params["start"], "free_end": params["end"]})
    assert page.status_code == 200
    assert "Find free rooms" in page.text
    assert "Borealis" in page.text.split("Available rooms")[1]
    assert "Atlas" not in page.text.split("Available rooms")[1]


@pytest.mark.parametrize("params", [{}, {"start": "bad", "end": "2026-12-09T11:00:00"}, {"start": "2026-12-09T10:00:00"}])
def test_free_rooms_rejects_missing_or_invalid_times(client, params):
    assert client.get("/api/rooms/free", params=params).status_code == 422


def test_free_room_page_rejects_incomplete_search(client):
    response = client.get("/", params={"free_start": "2026-12-09T10:00"})
    assert response.status_code == 422
    assert "both start and end" in response.json()["detail"]


def test_form_booking_conflict_shows_message_without_saving(client):
    room_id = client.get("/api/rooms").json()[0]["id"]
    booking = {"room_id": room_id, "title": "Meeting", "start": "2026-12-09T10:00", "end": "2026-12-09T11:00"}
    assert client.post("/book", data=booking, follow_redirects=False).status_code == 303
    response = client.post("/book", data={**booking, "start": "2026-12-09T10:30"})
    assert response.status_code == 409
    assert "already booked" in response.text
    assert len(client.get("/api/bookings").json()) == 1


def test_free_room_page_shows_when_no_rooms_are_available(client):
    for room in client.get("/api/rooms").json():
        client.post("/api/bookings", json={"room_id": room["id"], "title": "Meeting", "start": "2026-12-09T10:00", "end": "2026-12-09T11:00"})
    response = client.get("/", params={"free_start": "2026-12-09T10:00", "free_end": "2026-12-09T11:00"})
    assert "No rooms free" in response.text

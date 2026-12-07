import csv
import io
from datetime import date, timedelta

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


def test_today_bookings_show_each_room_seat_count_without_changing_api(client):
    rooms = client.get("/api/rooms").json()
    today = date.today()
    created = []
    for hour, (room, day, title) in enumerate((
        (rooms[0], today, "First meeting"),
        (rooms[1], today, "Second meeting"),
        (rooms[0], today + timedelta(days=1), "Tomorrow meeting"),
    ), start=9):
        response = client.post(
            "/api/bookings",
            json={
                "room_id": room["id"],
                "title": title,
                "start": f"{day}T{hour:02}:00:00",
                "end": f"{day}T{hour + 1:02}:00:00",
            },
        )
        assert response.status_code == 201
        created.append(response.json())

    response = client.get("/")
    assert response.status_code == 200
    assert "<th>Room</th><th>Seats</th><th>Title</th>" in response.text
    for room, title in ((rooms[0], "First meeting"), (rooms[1], "Second meeting")):
        assert f"<td>{room['name']}</td><td>{room['capacity']}</td><td>{title}</td>" in response.text
    assert "Tomorrow meeting" not in response.text

    bookings = client.get("/api/bookings", params={"day": today.isoformat()}).json()
    assert bookings == [
        {**created[0], "room_name": rooms[0]["name"]},
        {**created[1], "room_name": rooms[1]["name"]},
    ]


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

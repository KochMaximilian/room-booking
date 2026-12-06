import os
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient

from app import db
from app.main import create_app
from scripts.seed_today import seed_today


def test_seed_today_creates_bookings_for_each_room(db_path):
    seed_today(db_path)

    bookings = db.list_bookings(db_path, day=date.today().isoformat())
    assert len(bookings) == 4
    assert {booking["room_id"] for booking in bookings} == {
        room["id"] for room in db.list_rooms(db_path)
    }
    assert all(
        datetime.fromisoformat(booking["start"]) < datetime.fromisoformat(booking["end"])
        for booking in bookings
    )
    with TestClient(create_app(str(db_path))) as client:
        response = client.get("/")
    assert all(booking["title"] in response.text for booking in bookings)


def test_seed_today_is_repeatable_and_preserves_existing_bookings(db_path):
    room_id = db.list_rooms(db_path)[0]["id"]
    today = date.today()
    db.create_booking(
        db_path, room_id, "Existing meeting", f"{today}T16:00:00", f"{today}T17:00:00"
    )

    seed_today(db_path, today)
    first_run = db.list_bookings(db_path)
    seed_today(db_path, today)
    assert db.list_bookings(db_path) == first_run
    assert len(first_run) == 5

    seed_today(db_path, today + timedelta(days=1))
    assert len(db.list_bookings(db_path)) == 9


def test_seed_today_skips_occupied_slots_and_seeds_other_rooms(db_path):
    day = date(2026, 12, 9)
    rooms = db.list_rooms(db_path)
    existing = db.create_booking(
        db_path, rooms[0]["id"], "Existing meeting",
        "2026-12-09T08:45:00", "2026-12-09T09:15:00",
    )

    seed_today(db_path, day)
    bookings = db.list_bookings(db_path, day=day.isoformat())
    assert len(bookings) == 4
    assert [(b["room_id"], b["title"]) for b in bookings] == [
        (rooms[0]["id"], "Existing meeting"),
        (rooms[1]["id"], "Sprint planning"),
        (rooms[2]["id"], "Design review"),
        (rooms[3]["id"], "Project kickoff"),
    ]
    assert bookings[0]["id"] == existing["id"]

    seed_today(db_path, day)
    assert db.list_bookings(db_path, day=day.isoformat()) == bookings


def test_seed_script_initializes_configured_database(tmp_path):
    db_path = tmp_path / "demo.db"
    script = Path(__file__).resolve().parents[1] / "scripts" / "seed_today.py"
    env = {**os.environ, "ROOMS_DB": str(db_path)}
    for _ in range(2):
        subprocess.run([sys.executable, str(script)], cwd=tmp_path, env=env, check=True)

    assert len(db.list_bookings(db_path, day=date.today().isoformat())) == 4

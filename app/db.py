"""Data access for rooms and bookings (SQLite, standard library only)."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SEED_ROOMS = [
    ("Atlas", 8),
    ("Borealis", 4),
    ("Cosmos", 12),
    ("Delta", 2),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    room_id INTEGER NOT NULL REFERENCES rooms(id),
    title TEXT NOT NULL,
    start TEXT NOT NULL,
    end TEXT NOT NULL
);
"""


class BookingConflict(Exception):
    def __init__(self, start: str, end: str):
        self.start = start
        self.end = end
        super().__init__(f"Room is already booked from {start} to {end}. Choose another time or room.")


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)


def overlaps(start: datetime, end: datetime, booking: sqlite3.Row) -> bool:
    return start < parse_time(booking["end"]) and end > parse_time(booking["start"])


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | Path) -> None:
    """Create tables and add the seed rooms if the database is empty."""
    with connect(db_path) as conn:
        conn.executescript(SCHEMA)
        count = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO rooms (name, capacity) VALUES (?, ?)", SEED_ROOMS
            )


def list_rooms(db_path: str | Path) -> list[dict]:
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT id, name, capacity FROM rooms ORDER BY name"
        ).fetchall()
    return [dict(row) for row in rows]


def get_room(db_path: str | Path, room_id: int) -> dict | None:
    with connect(db_path) as conn:
        row = conn.execute(
            "SELECT id, name, capacity FROM rooms WHERE id = ?", (room_id,)
        ).fetchone()
    return dict(row) if row else None


def list_bookings(db_path: str | Path, day: str | None = None) -> list[dict]:
    """Return bookings, optionally only those starting on `day` (YYYY-MM-DD)."""
    query = (
        "SELECT b.id, b.room_id, r.name AS room_name, b.title, b.start, b.end "
        "FROM bookings b JOIN rooms r ON r.id = b.room_id"
    )
    params: tuple = ()
    if day:
        query += " WHERE substr(b.start, 1, 10) = ?"
        params = (day,)
    query += " ORDER BY b.start"
    with connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()

    return [dict(row) for row in sorted(rows, key=lambda row: parse_time(row["start"]))]


def list_free_rooms(db_path: str | Path, start: str, end: str) -> list[dict]:
    start_time, end_time = parse_time(start), parse_time(end)
    with connect(db_path) as conn:
        rooms = conn.execute("SELECT id, name, capacity FROM rooms ORDER BY name").fetchall()
        bookings = conn.execute("SELECT room_id, start, end FROM bookings").fetchall()
    occupied = {
        booking["room_id"] for booking in bookings if overlaps(start_time, end_time, booking)
    }
    return [dict(room) for room in rooms if room["id"] not in occupied]


def create_booking(
    db_path: str | Path, room_id: int, title: str, start: str, end: str
) -> dict:
    """Store a booking and return it. Times are ISO 8601 strings."""
    start_time, end_time = parse_time(start), parse_time(end)
    with connect(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        bookings = conn.execute(
            "SELECT start, end FROM bookings WHERE room_id = ?", (room_id,)
        ).fetchall()
        for booking in bookings:
            if overlaps(start_time, end_time, booking):
                raise BookingConflict(booking["start"], booking["end"])
        cursor = conn.execute(
            "INSERT INTO bookings (room_id, title, start, end) VALUES (?, ?, ?, ?)",
            (room_id, title, start, end),
        )
        booking_id = cursor.lastrowid
    return {
        "id": booking_id,
        "room_id": room_id,
        "title": title,
        "start": start,
        "end": end,
    }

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

    def start_time(row: sqlite3.Row) -> datetime:
        start = datetime.fromisoformat(row["start"])
        return start if start.tzinfo is not None else start.replace(tzinfo=timezone.utc)

    return [dict(row) for row in sorted(rows, key=start_time)]


def create_booking(
    db_path: str | Path, room_id: int, title: str, start: str, end: str
) -> dict:
    """Store a booking and return it. Times are ISO 8601 strings."""
    with connect(db_path) as conn:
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

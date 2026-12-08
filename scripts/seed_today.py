"""Add demo bookings for today to the room booking database."""

import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import db


def seed_today(db_path: str | Path, day: date | None = None) -> None:
    db.init_db(db_path)
    today = (day or date.today()).isoformat()
    rooms = db.list_rooms(db_path)
    existing = {
        (booking["room_id"], booking["title"], booking["start"], booking["end"])
        for booking in db.list_bookings(db_path, day=today)
    }
    meetings = [
        ("Team standup", "09:00:00", "09:30:00"),
        ("Sprint planning", "10:00:00", "11:00:00"),
        ("Design review", "11:30:00", "12:30:00"),
        ("Project kickoff", "14:00:00", "15:00:00"),
    ]
    for index, (title, start, end) in enumerate(meetings):
        booking = (
            rooms[index % len(rooms)]["id"],
            title,
            f"{today}T{start}",
            f"{today}T{end}",
        )
        if booking not in existing:
            try:
                db.create_booking(db_path, *booking)
            except db.BookingConflict:
                continue


if __name__ == "__main__":
    seed_today(os.environ.get("ROOMS_DB", "rooms.db"))

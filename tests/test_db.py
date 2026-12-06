from app import db


def test_seed_rooms_created(db_path):
    rooms = db.list_rooms(db_path)
    assert [r["name"] for r in rooms] == ["Atlas", "Borealis", "Cosmos", "Delta"]


def test_init_db_does_not_duplicate_rooms(db_path):
    db.init_db(db_path)
    assert len(db.list_rooms(db_path)) == 4


def test_get_room_unknown_returns_none(db_path):
    assert db.get_room(db_path, 999) is None


def test_create_and_list_booking(db_path):
    room = db.list_rooms(db_path)[0]
    created = db.create_booking(
        db_path, room["id"], "Sprint planning", "2026-12-09T10:00:00", "2026-12-09T11:00:00"
    )
    bookings = db.list_bookings(db_path)
    assert len(bookings) == 1
    assert bookings[0]["id"] == created["id"]
    assert bookings[0]["room_name"] == room["name"]


def test_list_bookings_filters_by_day(db_path):
    room_id = db.list_rooms(db_path)[0]["id"]
    db.create_booking(db_path, room_id, "Mon", "2026-12-07T09:00:00", "2026-12-07T10:00:00")
    db.create_booking(db_path, room_id, "Tue", "2026-12-08T09:00:00", "2026-12-08T10:00:00")
    titles = [b["title"] for b in db.list_bookings(db_path, day="2026-12-08")]
    assert titles == ["Tue"]


def test_list_bookings_orders_filtered_results_by_instant(db_path):
    room_id = db.list_rooms(db_path)[0]["id"]
    db.create_booking(db_path, room_id, "UTC", "2026-12-08T09:00:00", "2026-12-08T10:00:00")
    db.create_booking(db_path, room_id, "Earlier", "2026-12-08T10:00:00+02:00", "2026-12-08T11:00:00+02:00")
    db.create_booking(db_path, room_id, "Other day", "2026-12-09T01:00:00+02:00", "2026-12-09T02:00:00+02:00")
    titles = [b["title"] for b in db.list_bookings(db_path, day="2026-12-08")]
    assert titles == ["Earlier", "UTC"]

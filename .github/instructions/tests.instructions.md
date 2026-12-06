---
applyTo: "tests/**"
---

- Every endpoint has at least one success test and one error test.
- Database tests use the `db_path` fixture from `tests/conftest.py`.
- API tests use `TestClient` with `create_app(<temporary path>)`, never the real `rooms.db`.
- Test names say the behaviour: `test_rejects_booking_when_end_before_start`, not `test_booking_2`.

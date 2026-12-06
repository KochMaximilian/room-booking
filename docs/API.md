# API reference

All times are ISO 8601 (`2026-12-09T14:00:00`).

| Method | Path | What it does | Success |
|---|---|---|---|
| GET | `/api/rooms` | List all rooms | 200 |
| GET | `/api/bookings?day=YYYY-MM-DD` | List bookings, optionally for one day | 200 |
| POST | `/api/bookings` | Create a booking | 201 |

## POST /api/bookings

Body:

```json
{
  "room_id": 1,
  "title": "Design review",
  "start": "2026-12-09T14:00:00",
  "end": "2026-12-09T15:00:00"
}
```

Errors:

| Status | When |
|---|---|
| 404 | `room_id` does not exist |
| 422 | Body is missing a field or a field has the wrong type |

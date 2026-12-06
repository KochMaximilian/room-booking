# API reference

All times are ISO 8601 (`2026-12-09T14:00:00`).
Booking lists are ordered by start time, taking UTC offsets into account.
For ordering and overlap checks, times without an offset are treated as UTC. The optional `day`
filter matches the date in the stored start time, before offset conversion.
Bookings overlap when the new start is before the existing end and the new end
is after the existing start. Back-to-back bookings are allowed.

| Method | Path | What it does | Success |
|---|---|---|---|
| GET | `/api/rooms` | List all rooms | 200 |
| GET | `/api/rooms/free?start=...&end=...` | List rooms without overlapping bookings | 200 |
| GET | `/api/bookings?day=YYYY-MM-DD` | List bookings, optionally for one day | 200 |
| GET | `/api/bookings.csv` | Download all bookings as CSV | 200 |
| POST | `/api/bookings` | Create a booking | 201 |
| GET | `/?free_start=...&free_end=...` | Show the page and optional free-room results | 200 |
| POST | `/book` | Create a booking from the page and redirect home | 303 |

## GET /api/rooms/free

Pass `start` and `end` as ISO 8601 query parameters. Returns the same room
objects as `/api/rooms`, excluding rooms with overlapping bookings.

Errors:

| Status | When |
|---|---|
| 422 | `start` or `end` is missing or is not a valid datetime |

## GET /api/bookings.csv

Returns a `text/csv` attachment named `bookings.csv`. The columns are
`id,room,title,start,end`, ordered by start time. The room column contains the
room name. An empty export contains only the header. To prevent spreadsheet
formula execution, room names and titles starting with a tab, newline, or
carriage return after optional spaces, or starting with `=`, `+`, `-`, `@`,
or their full-width equivalents after whitespace, are prefixed with an
apostrophe.

Errors: No endpoint-specific error statuses.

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
| 409 | The room has an overlapping booking; choose another time or room |
| 422 | Body is missing a field or a field has the wrong type |

## GET /

The optional `free_start` and `free_end` query parameters show available rooms.
Provide both as ISO 8601 datetimes.

Errors:

| Status | When |
|---|---|
| 422 | Only one time is provided, or a time is not a valid datetime |

## POST /book

Submit `room_id`, `title`, `start`, and `end` as form fields.

Errors:

| Status | When |
|---|---|
| 404 | `room_id` does not exist |
| 409 | The room has an overlapping booking; the page shows a message |
| 422 | A form field is missing or has the wrong type |

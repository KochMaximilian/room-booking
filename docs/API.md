# API reference

All times are ISO 8601 (`2026-12-09T14:00:00`).
Booking lists are ordered by start time, taking UTC offsets into account.
For ordering, times without an offset are treated as UTC. The optional `day`
filter matches the date in the stored start time, before offset conversion.

| Method | Path | What it does | Success |
|---|---|---|---|
| GET | `/api/rooms` | List all rooms | 200 |
| GET | `/api/bookings?day=YYYY-MM-DD` | List bookings, optionally for one day | 200 |
| GET | `/api/bookings.csv` | Download all bookings as CSV | 200 |
| POST | `/api/bookings` | Create a booking | 201 |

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
| 422 | `end` is before or equal to `start`. `detail`: "End time must be after start time." |
| 422 | Body is missing a field or a field has the wrong type |

## POST /book (page form)

Creates a booking from the form on the page and redirects to `/` (303).
If `end` is before or equal to `start`, nothing is saved: the page is shown
again with status 422 and the message "End time must be after start time."

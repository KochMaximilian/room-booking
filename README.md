# Room Booking

A small meeting room booking app. FastAPI serves a JSON API under `/api` and one HTML page at `/`.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the page and http://127.0.0.1:8000/docs for the API docs.

## Demo bookings

With the virtual environment activated, run `python scripts/seed_today.py` from the
repository root to add four demo bookings for today. Running it again on the same
day will not duplicate them. The script uses `rooms.db` by default, or the database
specified by the `ROOMS_DB` environment variable, just like the app.

## Test it

```bash
python -m pytest
```

## Layout

- `app/main.py`: routes (API and page)
- `app/db.py`: SQLite data access
- `app/templates/index.html`: the page
- `tests/`: pytest tests
- `docs/`: API reference and team standards

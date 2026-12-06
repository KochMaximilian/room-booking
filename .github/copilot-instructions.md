# Room Booking: instructions for coding agents

## What this is

A meeting room booking app. Python, FastAPI, SQLite, one Jinja page.

## Layout

- `app/main.py`: routes. No SQL here.
- `app/db.py`: all data access.
- `app/templates/index.html`: the page. Logic stays in Python; the template only shows results.
- `tests/`: pytest.
- `docs/API.md`: API reference. `docs/standards.md`: team standards. Follow them.

## How to work

- Run tests with `python -m pytest` from the repository root, inside the `.venv`.
- Keep changes small: one issue, one pull request.
- Every new or changed endpoint gets tests and a `docs/API.md` update in the same change.
- Before you finish, run the full test suite, not just the file you changed.
- In the pull request description, list what changed and how you tested it.

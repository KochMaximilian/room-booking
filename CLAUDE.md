# Room Booking

The team's rules for coding agents live in `.github/copilot-instructions.md` and `docs/standards.md`. Read both before changing code and follow them.

Short version:

- Data access only in `app/db.py`, routes in `app/main.py`, logic in Python, the template only shows results.
- Parameterised SQL only.
- Every endpoint change: tests plus a `docs/API.md` update.
- Run the full suite with `python -m pytest` inside `.venv` before finishing.

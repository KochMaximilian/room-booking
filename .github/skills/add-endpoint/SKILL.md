---
name: add-endpoint
description: Checklist for adding or changing an API endpoint in this app. Use when a task adds a route, changes a route's input or output, or adds a new error case.
---

# Add or change an endpoint

Work through these steps in order.

1. **Data first.** Add or change the function in `app/db.py`. Parameterised SQL only.
2. **Route.** Add the route in `app/main.py`. It calls `app/db.py`, it does not write SQL.
3. **Errors.** Use the status codes from `docs/standards.md` (404 unknown id, 409 conflict, 422 invalid input). The `detail` tells the user what to do.
4. **Tests.** In `tests/`: one success test and one test per error case.
5. **Docs.** Update the table and the errors in `docs/API.md`.
6. **Page (only if the task asks for it).** Show the result in `app/templates/index.html`. No logic in the template.
7. **Check.** Run `python -m pytest` for the whole suite.

If a step still fails after 3 attempts, stop. Say what you tried and ask the person how to go on.

When done, say which of the 7 steps you did and which did not apply.

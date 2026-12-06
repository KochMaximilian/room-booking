# Team standards

## Errors

- Raise `HTTPException` with a status code and a `detail` a person can act on.
- `detail` says what is wrong and what to do: "End time must be after start time." not "Invalid input."
- 404 for unknown ids, 409 for conflicts with existing data, 422 for invalid input.

## Code

- Data access lives in `app/db.py`. Routes in `app/main.py` do not write SQL.
- Always use parameterised SQL (`?` placeholders). Never build SQL with f-strings or `+`.
- Keep functions small. One route, one job.

## Tests

- Every endpoint has at least one success test and one error test.
- Database tests use the `db_path` fixture; API tests use `TestClient` with a temporary database.

## Docs

- Every endpoint change updates `docs/API.md` in the same pull request.

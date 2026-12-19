# `/api/fulldatabasedetails` Design Document

## Intent and Why

Add a read-only GET endpoint that exports the complete social-media database as a list of full user records. The response shape mirrors the per-user result produced by `/api/fulluserprofile`, but aggregates that structure for every user in the `users` table and wraps the entire payload under a top-level `records` key. This lets consumers fetch the entire dataset in one call without repeated per-user requests.

## Goals

- Register `/api/fulldatabasedetails` as a GET route in `app.py` immediately after S7 (`/dashboard`).
- Accept no URL parameters.
- Create `apiendpoint/fulldatabasedetailsroute.py` with a `full_database_details_route_function(database_file_path: str) -> dict` helper.
- Return a dictionary whose key structure is exactly:
  ```json
  {
    "records": {
      "user_details": [
        { <full-user block 1> },
        { <full-user block 2> },
        ...
      ]
    }
  }
  ```
- Re-use the per-user construction logic from `apiendpoint/fulluserprofileroute.py` for each user.

## Non-Goals

- No pagination, filtering, or field selection.
- No changes to `/api/fulluserprofile` behavior.
- No new dependencies.

## Anti-Goals

- Do not stream or chunk the response.
- Do not modify `README.md`.
- Do not rename or refactor unrelated files or functions.

## Constraints

- Python 3.15, Flask, sqlite3 only (standard library + existing project deps).
- Preserve existing ladder-style `try/except` blocks and logging style in `app.py`.
- Maintain strict sequential STEP numbering in `app.py` (insert new S8, shift existing S8 onward).
- Apply the one-blank-space-around-`=` rule in modified Python scripts.
- No modifications to `README.md`.

## How It Gets Built

### New file

`apiendpoint/fulldatabasedetailsroute.py` will define `full_database_details_route_function(database_file_path: str) -> dict`.

Behavior:
1. Validate/create `Path` object for `database_file_path`.
2. Query all distinct `user_id` values from the `users` table.
3. For each `user_id`, call `full_user_profile_route_function(database_file_path, user_id)` from `apiendpoint.fulluserprofileroute`.
4. If any per-user call returns `ERROR`, return an error dictionary with `file_name='Full-Database-Details-Route-Function'` and a descriptive `message` including the failing `user_id`.
5. On success, collect each per-user `message` into a list under `user_details` inside `records`.
6. Return a success dictionary with the same `file_name` and `step` conventions as other route helpers.

### Modified file

`app.py` will:
- Import `full_database_details_route_function` from `apiendpoint.fulldatabasedetailsroute`.
- Insert a new route function `full_database_details()` immediately after the `/dashboard` route (old S7), with URL `/api/fulldatabasedetails`, methods `GET`.
- The route fetches no URL parameters, calls `full_database_details_route_function(database_file_path=str(dummy_database_file_path))`, and returns the helper's `message` under the top-level `records` key.
- Maintain identical error-handling and logging patterns as existing routes.
- Existing `S8` (`/api/profile`) becomes `S9`, `S9` becomes `S10`, `S10` becomes `S11`, and `S11` becomes `S12`.

## Notes

- A per-user helper call per row is acceptable because the data-generation project already uses many separate connections per route; consistency is preserved rather than optimized.
- For an empty database the route returns HTTP 200 with `"user_details": []`.

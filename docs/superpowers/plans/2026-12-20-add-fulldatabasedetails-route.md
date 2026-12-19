# Add `/api/fulldatabasedetails` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a new GET endpoint `/api/fulldatabasedetails` that returns the entire social-media database as a list of full user records, wrapped as `{"records": {"user_details": [...]}}`.

**Architecture:** Create `apiendpoint/fulldatabasedetailsroute.py` with a helper that queries every `user_id` from `users`, calls the existing `full_user_profile_route_function` for each user, and aggregates the results. Insert a new route in `app.py` with the next available STEP number, shifting subsequent STEP numbers.

**Tech Stack:** Python 3.15, Flask, sqlite3.

**Spec:** `docs/superpowers/specs/2026-12-20-fulldatabasedetails-design.md`

## Global Constraints

- Never modify `README.md`.
- Preserve existing business logic, APIs, function signatures, exception ladders, and coding style.
- Apply exactly one blank space before and after every standalone `=` assignment or keyword-argument operator in modified Python scripts.
- Maintain sequential STEP numbering with no gaps or duplicates.
- No new dependencies.

## Review Focus

- New route must be inserted after `/dashboard` (old S7) and before `/api/profile` (old S8).
- Subsequent STEP numbers must be incremented by one.
- Helper must use the existing `full_user_profile_route_function`; do not duplicate its query logic.
- Response must wrap under `records` then `user_details`.
- Empty `users` table must return HTTP 200 with an empty list.

---

### Task 1: Create `apiendpoint/fulldatabasedetailsroute.py`

**Files:**
- Create: `apiendpoint/fulldatabasedetailsroute.py`

**Interfaces:**
- Consumes: `full_user_profile_route_function(database_file_path: str, user_id: str) -> dict` from `apiendpoint.fulluserprofileroute`
- Produces: `full_database_details_route_function(database_file_path: str) -> dict`

- [ ] **Step 1: Implement `full_database_details_route_function(database_file_path: str) -> dict`**

```python
# Define "full_database_details_route_function" Function
def full_database_details_route_function(database_file_path: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '1', 'message' : str(error)}

    # Importing User-Defined Function:S2
    try:
        from apiendpoint.fulluserprofileroute import full_user_profile_route_function
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '2', 'message' : str(error)}

    # Creating Database File Path Object:S3
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching All User Identifiers:S4
    try:
        full_database_details_db_connection = sqlite3.connect(database_file_path_object)
        full_database_details_db_cursor = full_database_details_db_connection.cursor()
        user_id_rows = full_database_details_db_cursor.execute('SELECT user_id FROM users').fetchall()
        full_database_details_db_connection.close()
        user_id_list = [user_id_row[0] for user_id_row in user_id_rows if user_id_row[0] is not None]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '4', 'message' : str(error)}

    # Building Full Database Details Response For Each User:S5
    try:
        user_details_list = []
        for user_id in user_id_list:
            user_profile_route_function_response = full_user_profile_route_function(database_file_path = str(database_file_path), user_id = str(user_id))
            if user_profile_route_function_response['status'] == 'ERROR':
                return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '5', 'message' : f"Failed to fetch details for user_id '{user_id}': {user_profile_route_function_response['message']}"}
            user_details_list.append(user_profile_route_function_response['message'])
        full_database_details_route_function_response_data = {'records' : {'user_details' : user_details_list}}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '5', 'message' : str(error)}

    # Returning JSON Response:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '6', 'message' : full_database_details_route_function_response_data}
```

### Task 2: Update `app.py`

**Files:**
- Modify: `app.py:20-22` (import block)
- Modify: `app.py:119-153` (insert new route after `/dashboard` S7)
- Modify: `app.py:153-254` (increment STEP numbers for existing routes)

**Interfaces:**
- Consumes: `full_database_details_route_function(database_file_path: str) -> dict`
- Produces: new Flask route `/api/fulldatabasedetails`

- [ ] **Step 2: Add import**

Insert after the `full_user_profile_route_function` import:

```python
from apiendpoint.fulldatabasedetailsroute import full_database_details_route_function
```

- [ ] **Step 3: Insert new route after S7**

After the `/dashboard` route block ends, add:

```python
    # Define Full Database Details "/api/fulldatabasedetails" Route:S8
    @flask_app.route('/api/fulldatabasedetails', methods = ['GET'])
    def full_database_details():
        try:
            # Calling "full_database_details_route_function" Function
            full_database_details_route_function_response = full_database_details_route_function(database_file_path = str(dummy_database_file_path))
            if full_database_details_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : full_database_details_route_function_response['message']['records']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif full_database_details_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{full_database_details_route_function_response['file_name']}:{full_database_details_route_function_response['step']}] - {full_database_details_route_function_response['message']}")
                response = (jsonify({'message' : full_database_details_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S8] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response
```

- [ ] **Step 4: Renumber subsequent STEP labels**

Update comments and `print` strings so that the old S8 becomes S9, S9 becomes S10, S10 becomes S11, and S11 becomes S12.

### Task 3: Validation

- [ ] **Step 5: Verify file locations and imports**

- Confirm `apiendpoint/fulldatabasedetailsroute.py` exists and `apiendpoint/getroute/` does not exist.
- Grep for `apiendpoint\.getroute` in `*.py` files; expect zero matches.
- Grep for `App:S` in `app.py`; expect S1–S13 sequential.

- [ ] **Step 6: Compile modified files**

```bash
.venv/bin/python -m py_compile app.py
.venv/bin/python -m py_compile apiendpoint/fulldatabasedetailsroute.py
.venv/bin/python -m py_compile apiendpoint/fulluserprofileroute.py
```

- [ ] **Step 7: Clean caches and verify README**

1. Remove all project-level `__pycache__` directories.
2. Confirm none remain.
3. Confirm `README.md` is unchanged in `git status`.

## Self-Review

- Spec coverage: route, helper, import, renumbering, validation all covered.
- Step scan: each step is one concrete action.
- Type consistency: helper consumes existing per-user helper; signatures unchanged.
- Review Focus: insertion point, STEP renumbering, response shape, empty table, README protection — all addressed.
- Proportion: concise plan for a single new route.

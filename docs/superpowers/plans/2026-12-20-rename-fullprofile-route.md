# Rename `/api/fullprofile` to `/api/fulluserprofile` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rename the Flask route `/api/fullprofile` to `/api/fulluserprofile`, rename the handler function `full_profile_route_function` to `full_user_profile_route_function`, and rename the module file from `fullprofileroute.py` to `fulluserprofileroute.py` while updating its single import reference in `app.py`.

**Architecture:** The change is a pure identifier rename. The route handler lives in `apiendpoint/getroute/fullprofileroute.py`; the Flask app in `app.py` imports it and registers the `/api/fullprofile` GET route. No other Python files or runtime behavior change.

**Tech Stack:** Python 3.15, Flask, SQLite.

**Spec:** User request: "change the api route name from `/api/fullprofile` to `/api/fulluserprofile` and similarly change the function name. file name accordingly".

## Global Constraints

- Never modify, overwrite, delete, rename, or reformat `README.md`.
- Read every `.py` file before making any changes.
- Preserve existing functionality, exception ladders, and coding style.
- Maintain sequential STEP numbering in any modified scripts.
- Apply exactly one blank space before and after every standalone `=` assignment or keyword-argument operator in modified Python scripts.
- No unapproved dependency changes.

## Review Focus

- Import path in `app.py` must match the new file name exactly, or the app fails at startup.
- Route URL string in `app.py` must become `/api/fulluserprofile`.
- Function name in both `app.py` import and the route handler module must match exactly.
- Old `apiendpoint/getroute/fullprofileroute.py` must not remain alongside the new file.
- README is intentionally unchanged despite documentation references; this is a known inconsistency per the user's instruction to modify only code.

---

### Task 1: Rename route module and function, update `app.py` import and route

**Files:**
- Rename: `apiendpoint/getroute/fullprofileroute.py` → `apiendpoint/getroute/fulluserprofileroute.py`
- Modify: `app.py:20` (import line)
- Modify: `app.py:153-165` (route decorator, function name, and call)

**Interfaces:**
- Consumes: nothing (pure rename)
- Produces: `full_user_profile_route_function` exported from `apiendpoint.getroute.fulluserprofileroute`

- [ ] **Step 1: Read the target module and `app.py` section already inspected**

Verified `apiendpoint/getroute/fullprofileroute.py` defines `full_profile_route_function`. Verified `app.py` imports and registers it as `/api/fullprofile` route `full_profile()`.

- [ ] **Step 2: Create `apiendpoint/getroute/fulluserprofileroute.py` with the renamed function**

Copy the entire contents of `fullprofileroute.py` into `fulluserprofileroute.py`, replacing only the function definition line and top comment:

```python
# Define "full_user_profile_route_function" Function
def full_user_profile_route_function(database_file_path: str, user_id: str) -> dict:
```

All internal logic, step labels, and the returned `file_name` metadata value `Full-Profile-Route-Function` remain unchanged.

- [ ] **Step 3: Update `app.py` import and route**

In `app.py`:

1. Replace the import:
   ```python
   from apiendpoint.getroute.fulluserprofileroute import full_user_profile_route_function
   ```

2. Replace the route decorator and handler:
   ```python
   # Define Full User Profile "/api/fulluserprofile" Route:S9
   @flask_app.route('/api/fulluserprofile', methods = ['GET'])
   def full_user_profile():
   ```

3. Replace all references to `full_profile_route_function` and `full_profile_route_function_response` inside that route block with `full_user_profile_route_function` and `full_user_profile_route_function_response` respectively, keeping the surrounding ladder-style `try/except` and log-call style intact.

- [ ] **Step 4: Remove the old module file**

Delete `apiendpoint/getroute/fullprofileroute.py`.

- [ ] **Step 5: Post-modification validation**

1. Re-read `apiendpoint/getroute/fulluserprofileroute.py`.
2. Re-read the modified `app.py` S2 and S9 sections.
3. Static logical dry-run: confirm import path, function name, route URL, variable names, and response handling align.
4. Compile both modified Python scripts from the project root using the virtual environment:
   ```bash
   .venv/bin/python -m py_compile app.py
   .venv/bin/python -m py_compile apiendpoint/getroute/fulluserprofileroute.py
   ```
5. Recursively find and delete all `__pycache__` directories.
6. Verify zero `__pycache__` directories remain.
7. Confirm `README.md` is untouched (no byte changes).

- [ ] **Step 6: Commit**

```bash
git add app.py apiendpoint/getroute/fulluserprofileroute.py
git rm apiendpoint/getroute/fullprofileroute.py
git commit -m "refactor: rename /api/fullprofile route, handler, and module to fulluserprofile"
```

## Self-Review

- Spec coverage: route rename, function rename, file rename, and import update are all covered.
- Step scan: each step is a single action with a checkable result.
- Type consistency: function signature unchanged except name; return shape unchanged.
- Review Focus: import mismatch, URL mismatch, function-name mismatch, stale file, README protection — all addressed in task steps.
- Proportion: plan is concise for a three-file rename.

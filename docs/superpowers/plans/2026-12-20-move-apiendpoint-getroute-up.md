# Move `apiendpoint/getroute/*.py` to `apiendpoint/` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move all Python modules from `apiendpoint/getroute/` up one level into `apiendpoint/`, update all import references in project Python code, delete the now-empty `apiendpoint/getroute/` directory, and leave `README.md` untouched.

**Architecture:** This is a pure file relocation. The seven modules (`homeroute.py`, `healthroute.py`, `dashboardroute.py`, `profileroute.py`, `fulluserprofileroute.py`, `userpostsroute.py`, `postroute.py`) currently live under `apiendpoint/getroute/` and are imported in `app.py` as `apiendpoint.getroute.<module>`. After the move they will be imported as `apiendpoint.<module>`. No other Python files reference this package.

**Tech Stack:** Python 3.15, Flask, SQLite.

**Spec:** User request: "move all the python script which are present inside `apiendpoint/getroute` to `apiendpoint` then delete the `getroute` and all the reference except README.md file".

## Global Constraints

- Never modify, overwrite, delete, rename, or reformat `README.md`.
- Preserve existing functionality, exception ladders, and coding style.
- Maintain sequential STEP numbering in any modified scripts.
- Apply exactly one blank space before and after every standalone `=` assignment or keyword-argument operator in modified Python scripts.
- No unapproved dependency changes.

## Review Focus

- Every `apiendpoint.getroute` import in `app.py` must change to `apiendpoint`.
- No duplicate modules must remain in `apiendpoint/getroute/` after the move.
- The `apiendpoint/getroute/` directory must be removed entirely (no `__init__.py`, `__pycache__`, or stray files).
- `README.md` references to `apiendpoint/getroute/` remain intentionally unchanged, creating a known documentation/ code-path inconsistency per user instruction.

---

### Task 1: Move modules and update imports

**Files:**
- Move: `apiendpoint/getroute/homeroute.py` → `apiendpoint/homeroute.py`
- Move: `apiendpoint/getroute/healthroute.py` → `apiendpoint/healthroute.py`
- Move: `apiendpoint/getroute/dashboardroute.py` → `apiendpoint/dashboardroute.py`
- Move: `apiendpoint/getroute/profileroute.py` → `apiendpoint/profileroute.py`
- Move: `apiendpoint/getroute/fulluserprofileroute.py` → `apiendpoint/fulluserprofileroute.py`
- Move: `apiendpoint/getroute/userpostsroute.py` → `apiendpoint/userpostsroute.py`
- Move: `apiendpoint/getroute/postroute.py` → `apiendpoint/postroute.py`
- Modify: `app.py:16-22` (import lines)

**Interfaces:**
- Consumes: all seven route helper functions (signatures unchanged)
- Produces: same seven functions now importable from `apiendpoint.<module>`

- [ ] **Step 1: Move the seven Python files**

Use shell `mv` to move each module from `apiendpoint/getroute/` to `apiendpoint/`.

- [ ] **Step 2: Update `app.py` imports**

Replace the block in `app.py:S2`:

```python
from apiendpoint.getroute.homeroute import home_route_function
from apiendpoint.getroute.healthroute import health_route_function
from apiendpoint.getroute.dashboardroute import dashboard_route_function
from apiendpoint.getroute.profileroute import profile_route_function
from apiendpoint.getroute.fulluserprofileroute import full_user_profile_route_function
from apiendpoint.getroute.userpostsroute import user_posts_route_function
from apiendpoint.getroute.postroute import post_route_function
```

with:

```python
from apiendpoint.homeroute import home_route_function
from apiendpoint.healthroute import health_route_function
from apiendpoint.dashboardroute import dashboard_route_function
from apiendpoint.profileroute import profile_route_function
from apiendpoint.fulluserprofileroute import full_user_profile_route_function
from apiendpoint.userpostsroute import user_posts_route_function
from apiendpoint.postroute import post_route_function
```

- [ ] **Step 3: Remove the empty `apiendpoint/getroute/` directory and any leftover pycache**

Delete `apiendpoint/getroute/` recursively.

- [ ] **Step 4: Post-modification validation**

1. List `apiendpoint/` and confirm the seven modules are present.
2. Confirm `apiendpoint/getroute/` no longer exists.
3. Grep the project for `apiendpoint\.getroute` in `*.py` files and confirm zero matches.
4. Re-read the modified `app.py` import section.
5. Compile the modified `app.py` from the project root using the virtual environment:
   ```bash
   .venv/bin/python -m py_compile app.py
   ```
6. Recursively find and delete all project-level `__pycache__` directories.
7. Verify zero project-level `__pycache__` directories remain.
8. Confirm `README.md` remains untouched via `git status`.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "refactor: move apiendpoint/getroute modules up to apiendpoint"
```

## Self-Review

- Spec coverage: file relocation, import updates, directory deletion, README protection all covered.
- Step scan: each step is a single action with a checkable result.
- Type consistency: no signatures change, only import paths.
- Review Focus: import mismatch, stale files, leftover directory, README protection — all addressed.
- Proportion: concise plan for a directory move.

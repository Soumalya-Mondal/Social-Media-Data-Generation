# Social Media Data Generation

**A Python, SQLite, and Flask toolkit for generating synthetic social-media datasets and exploring relational data models.**

The project combines a relational social-media schema with generators for fictional accounts, profiles, follow relationships, posts, reactions, and comments. Profiles include SQLite-generated usernames and formatted birth dates, plus country names and ISO 3166-1 alpha-3 country codes. The standalone `createdummyrecords.py` script initializes and populates the databases. A separate Flask application, `app.py`, serves a JSON welcome response with host system information, per-table row counts, a four-field user summary, posts with author names, and a nine-field profile selected by user ID. User and post lists have configurable record limits, but their HTTP response fields are fixed. Handled requests are logged to a separate SQLite database. It is intended as a development and experimentation tool for working with social-media-shaped data without relying on a live platform or real user records.

**Project version:** `0.1.0` · **Python requirement:** `>=3.15` · **Storage:** SQLite · **Dependency management:** uv · **License:** [MIT](LICENSE)

> [!IMPORTANT]
> **From the repository root, install dependencies, configure `.env`, create the required directories with `mkdir -p database log`, run `uv run --locked createdummyrecords.py`, and then start the API with `uv run --locked app.py`.** Generation and serving are separate operations: `app.py` does not initialize tables, generate records, or reset either database. `GET /` returns a welcome message and system information, `GET /database` returns row counts for the six social-media tables, `GET /api/users` returns up to 10 four-field user summaries, and `GET /api/posts` returns up to 10 posts with `author`, `post_title`, and `post_body`. Both list endpoints accept `?records=25` and ignore `fields`. `GET /api/profile?userid=<user-id>` returns a top-level 9-field object; missing or empty `userid` returns HTTP `400`, while an unmatched nonempty ID returns HTTP `200` with a default email and `Unknown` placeholders. Inspect all generation output and validate the databases before serving them: the generator currently continues after errors and prints its final success line unconditionally.

> [!WARNING]
> **Running `createdummyrecords.py` attempts to delete and recreate both `database/DummySocialMedia.db` and `log/ServerLog.db`.** Back up any data and request logs you need before generation, and stop the Flask server and other database users first. Restarting `app.py` alone preserves the existing dataset and logs. The generator has no reset confirmation or dry-run mode, and even invalid configuration does not prevent it from reaching the reset stage.

## Contents

- [Overview](#overview)
- [Architecture and repository structure](#architecture-and-repository-structure)
- [Requirements and technology stack](#requirements-and-technology-stack)
- [Installation and quick start](#installation-and-quick-start)
- [Configuration](#configuration)
- [HTTP endpoints](#http-endpoints)
  - [Profile lookup by user ID](#get-apiprofile--profile-lookup-by-user-id)
- [Request logging](#request-logging)
- [Database Table Schema](#database-table-schema)
- [Data-generation modules](#data-generation-modules)
- [Response contract and error handling](#response-contract-and-error-handling)
- [Inspecting and validating the database](#inspecting-and-validating-the-database)
- [Troubleshooting](#troubleshooting)
- [Security, performance, and operational considerations](#security-performance-and-operational-considerations)
- [Development notes](#development-notes)
- [License](#license)

## Overview

The codebase has four main responsibilities:

1. **Schema initialization:** create tables for accounts, profiles, follows, posts, reactions, and comments, plus `server_log` in a separate database.
2. **Synthetic data generation:** populate accounts, profiles, follows, posts with authorship and visibility, positive/negative reactions, and comments.
3. **HTTP responses:** independently start a Flask development server against existing databases, with JSON welcome/system-information, database row-count, user-list, post-list, and single-profile lookup routes.
4. **Request logging:** record handled requests and their response status codes in `log/ServerLog.db`.

### Current implementation status

| Component | Status |
| --- | --- |
| `createdummyrecords.py` | Standalone executable script; loads `.env`, resets both fixed database paths, initializes both schemas, and attempts the complete generation pipeline; no callable `create_dummy_records()` function |
| `createrecords/*.py` | Six reusable modules for schema creation and record generation |
| `app.py` | Executable Flask application against existing databases; registers `GET /`, `GET /database`, `GET /api/users`, `GET /api/posts`, and `GET /api/profile` without running generation |
| `apiendpoint/gethomeroute.py` | Defines `get_home_route_function()` to supply the welcome result and host CPU, memory, storage, and OS information |
| `apiendpoint/getdatabaseroute.py` | Defines `get_database_route_function(dummy_database_file_path)` to query row counts for all six tables |
| `apiendpoint/getusersroute.py` | Defines `get_users_route_function(dummy_database_file_path, records_limit, requested_fields=None)` to validate optional field selection for direct Python calls and return four-field user summaries; the HTTP route always requests all four fields |
| `apiendpoint/getpostroute.py` | Defines `get_post_route_function(database_file_path, records_limit)` to return limited posts joined with profile names, with `author`, `post_title`, and `post_body` fields and `Unknown` fallbacks |
| `apiendpoint/getprofileroute.py` | Defines `get_profile_route_function(database_file_path, user_id)` to return one joined account/profile dictionary, with a default email and `Unknown` values when no match exists |
| `log/writeserverlog.py` | Defines `write_server_log(...)` to append request metadata to the separate `server_log` table |
| JSON output | Welcome message and system information from `GET /`, table counts from `GET /database`, user details from `GET /api/users`, post details from `GET /api/posts`, and a single profile from `GET /api/profile`; logs, follows, reactions, comments, and custom exports require manual SQLite queries |

`createdummyrecords.py` attempts all six stages in the following order. A returned `ERROR` or caught exception is printed, but does not stop later stages:

| Stage | Function | Behavior |
| --- | --- | --- |
| 1. Initialize schemas | `db_table_create()` | Creates `server_log` in the log database, then `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` in the social-media database |
| 2. Generate accounts and profiles | `users_generator()` | Inserts credentials into `users` and identity, birth-date components, address, country name/code, and bio data into `profiles`; SQLite derives `user_name` and `user_birth_date` |
| 3. Generate follows | `followers_generation()` | Samples directed user pairs, excluding self-follows and duplicates within the call |
| 4. Generate posts | `posts_generator()` | Inserts titles, multi-paragraph bodies, authors in `posts.user_id`, visibility, and timestamps |
| 5. Generate reactions | `post_likes()` | Inserts `LIKES_COUNT` unique user–post reactions, capped at the number of possible pairs; each is a `Like` or `Dislike` |
| 6. Generate comments | `comments_generator()` | Inserts synthetic text for independently sampled user–post pairs |

With positive user/post counts and non-negative follow/reaction/comment counts, a successful fresh run produces:

| Table | Row count |
| --- | --- |
| `users` | `USERS_COUNT` |
| `profiles` | `USERS_COUNT` |
| `follows` | Actual sampled unique pairs; at most `min(FOLLOWERS_COUNT, USERS_COUNT × (USERS_COUNT - 1))` |
| `posts` | `POSTS_COUNT` |
| `likes` | `min(LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` |
| `comments` | `COMMENTS_COUNT` |

`server_log` is stored separately and is not included in these counts or in `/database`. Generation does not insert request-log rows; application requests append them after the server starts.

## Architecture and repository structure

### Generation flow

```mermaid
flowchart TD
    A[Run createdummyrecords.py from the repository root] --> B[Resolve fixed database paths, load .env, and parse all five counts]
    B --> D[Delete DummySocialMedia.db and ServerLog.db if they exist]
    D --> E[Call db_table_create]
    E --> E1[Create server_log in ServerLog.db]
    E1 --> F[Create six social-media tables in DummySocialMedia.db]
    F --> G[Generate accounts in users]
    G --> H[Generate profiles with country codes for all account IDs]
    H --> I[Generate follows]
    I --> J[Generate posts with authors and visibility]
    J --> K[Generate the configured number of unique reactions, capped at all user–post pairs]
    K --> L[Generate comments for random user–post pairs]
    L --> M[Print the final success line and exit]
    M -. After checking output and validating the databases .-> N[Separately run app.py on port 5000 and serve five GET routes]
    N --> O[Append handled request metadata to ServerLog.db]
```

The diagram shows the intended two-command workflow. The generator prints each stage's result, does not return a pipeline result dictionary, and does not start Flask. Its error handlers print diagnostics and continue; the final `SUCCESS - Dummy Records Created Successfully` line is unconditional. A normal exit or that line alone does **not** prove all stages succeeded. Check for earlier `ERROR` messages and inspect table counts and integrity. `app.py` has no dependency on the generator's exit status and performs no startup database validation; its setup and server-start exception handlers exit with status `1`.

The parent directories of both database files must already exist; neither script nor `db_table_create()` creates them. The generator attempts to delete both existing files before schema initialization. A log-schema failure can therefore leave both previous database files deleted. Starting only `app.py` does not repair missing files or tables: `/` can still succeed, data routes can return HTTP `500`, and request logging can fail silently.

The welcome helper reads host system information without querying the social-media database. `/database` queries the current table counts on each request. `/api/users` queries a fixed four-field user summary, while `/api/posts` queries posts joined with author profile names. These two list endpoints use a request-specific record limit (default `10`) and ignore `fields`. The user helper still supports field selection when called directly from Python. `/api/profile` queries a single joined account/profile record using the required `userid` parameter. All five route handlers also attempt to write a request log. None of the data-query helpers checks integrity, enforces relationships, or verifies that counts match the generation configuration.

Each post stores its author directly in `posts.user_id`; there is no separate author-mapping stage.

### Repository layout

```text
Social-Media-Data-Generation/
├── app.py                          # Serve existing data through five Flask routes
├── apiendpoint/
│   ├── gethomeroute.py              # Welcome and host system-information helper for GET /
│   ├── getdatabaseroute.py          # Six-table row-count helper for GET /database
│   ├── getusersroute.py             # Four-field user summaries; direct-call field selection
│   ├── getpostroute.py              # Limited post titles/bodies with title-cased author names
│   └── getprofileroute.py           # Single profile by user ID; placeholder object when unmatched
├── createdummyrecords.py           # Standalone destructive reset and generation script
├── createrecords/
│   ├── dbtablecreate.py             # Six social-media tables and a separate server_log table
│   ├── usersgenerator.py            # Accounts and matching profiles with country names/codes
│   ├── followersgeneration.py       # Directed follow relationships
│   ├── postsgenerator.py            # Posts, authorship, and visibility
│   ├── postlikes.py                 # Count-limited unique Like/Dislike reactions
│   └── commentsgenerator.py         # Randomly assigned comments
├── database/
│   └── DummySocialMedia.db          # Created by the generator; ignored by Git
├── log/
│   ├── writeserverlog.py            # Request-log insertion helper
│   └── ServerLog.db                 # Created during schema initialization; ignored by Git
├── .env.example                    # Example generation counts
├── .gitignore                      # Excludes local configuration and generated files
├── .python-version                 # Python interpreter selection: 3.15
├── pyproject.toml                  # Project metadata and direct dependencies
├── uv.lock                         # Locked dependency resolution
├── LICENSE                         # MIT License and copyright notice
└── README.md
```

`.env`, `.venv/`, Python bytecode, and files matching `*.db` anywhere in the repository are excluded from version control by `.gitignore`. The `database/` directory itself is not ignored, and the logging source file is tracked.

The tree includes runtime-generated database files. Create `database/` before generation; `log/` is supplied with the source checkout, but its database file is generated at runtime. SQLite creates the files, not their parent directories.

`apiendpoint/`, `createrecords/`, and `log/` have no `__init__.py` files; Python imports them as namespace packages when the repository root is on `sys.path`. Run the documented commands from the repository root. Both executable scripts add the current working directory to `sys.path`. When using support functions with databases outside the repository, keep the repository root importable; database paths do not locate the project's source code for you.

### Function reference

Schema and generation functions return `dict[str, str]` using the [shared response contract](#response-contract-and-error-handling). The API helpers use the same metadata fields, but `get_home_route_function()` adds `system_info`, `get_database_route_function()` returns a dictionary of table counts in `message`, the user/post helpers return lists of detail dictionaries in `message`, and `get_profile_route_function()` returns a single profile dictionary in `message`. The logging helper returns `None` on success or an error dictionary on failure.

| Module | Function signature | Responsibility |
| --- | --- | --- |
| `createrecords.dbtablecreate` | `db_table_create(dummy_database_file_path: str, log_database_file_path: str)` | Create the log table and six social-media tables without creating parent directories |
| `createrecords.usersgenerator` | `users_generator(dummy_database_file_path: str, user_count: int)` | Insert accounts, then profiles for all account IDs |
| `createrecords.followersgeneration` | `followers_generation(dummy_database_file_path: str, followers_count: int)` | Attempt random, non-self follow relationships |
| `createrecords.postsgenerator` | `posts_generator(dummy_database_file_path: str, post_count: int)` | Insert post records |
| `createrecords.postlikes` | `post_likes(dummy_database_file_path: str, likes_count: int)` | Insert the requested number of unique user–post reactions, capped at the possible pair count |
| `createrecords.commentsgenerator` | `comments_generator(dummy_database_file_path: str, comment_count: int)` | Insert comments for randomly selected posts and users |
| `apiendpoint.gethomeroute` | `get_home_route_function()` | Return the welcome message, host system information, and internal success metadata |
| `apiendpoint.getdatabaseroute` | `get_database_route_function(dummy_database_file_path: str)` | Query current counts for `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` |
| `apiendpoint.getusersroute` | `get_users_route_function(dummy_database_file_path: str, records_limit: int, requested_fields: list \| None = None)` | Validate optional field selection, join `users` and `profiles` on `user_id`, apply `LIMIT ?`, and return selected fields from the four-field summary with `Unknown` fallbacks |
| `apiendpoint.getpostroute` | `get_post_route_function(database_file_path: str, records_limit: int)` | Join `posts` and `profiles` on `user_id`, apply `LIMIT ?`, and return string-valued author names, titles, and bodies |
| `apiendpoint.getprofileroute` | `get_profile_route_function(database_file_path: str, user_id: str)` | Join `users` and `profiles`, query `WHERE u.user_id = ?`, and return one 9-field profile dictionary or the same keys with a default email and `Unknown` placeholders |
| `log.writeserverlog` | `write_server_log(log_database_file_path: str, request_method: str, request_path: str, request_parameter: str, response_status_code: int, client_ip: str)` | Append a timestamped request log; return `None` on success or an error dictionary on failure |

For direct calls, initialize the schema and generate accounts/profiles before posts, then generate reactions and comments. Follow generation only depends on accounts. The generators do not initialize missing tables for you. See the [programmatic generation example](#alternative-generate-a-separate-dataset-programmatically) for a complete sequence that preserves the main database.

The six `createrecords/` modules, the five API helpers, and `log/writeserverlog.py` define callable functions; executing these support files directly only defines those functions. `createdummyrecords.py` and `app.py` both have `if __name__ == '__main__'` blocks: executing the former runs generation, and executing the latter starts Flask. Importing either script does not run its main block. There is no `create_dummy_records()` function to import; use the support functions for programmatic generation. The Flask object and routes are also defined inside `app.py`'s main block, so it is not currently exposed as an importable Flask CLI/WSGI application.

## Requirements and technology stack

### Runtime requirements

- **Python 3.15 or newer**, as declared in `pyproject.toml`. `.python-version` selects the `3.15` interpreter series.
- **uv** for the recommended dependency installation and execution workflow.
- A Python build with **SQLite support**. The schema uses stored generated columns, requiring SQLite **3.31.0 or newer**.
- Existing parent directories and write access for both database files, including permission to replace both the dataset and the request-log database.
- IANA time-zone data for `Asia/Kolkata` when running any record generator. Some systems need an additional system time-zone package or the Python `tzdata` package. The lockfile includes `tzdata` as a Windows-only transitive dependency of Faker, not as an unconditional project dependency.

SQLite is accessed through Python's standard-library `sqlite3` module; no separate database server is required. The SQLite command-line tool is optional.

### Direct dependencies

| Dependency | Declared requirement | Version in `uv.lock` | Role |
| --- | --- | --- | --- |
| `argon2-cffi` | `>=25.1.0` | `25.1.0` | Password hashing in the account generator |
| `faker` | `>=40.69.0` | `40.83.0` | Fictional names, emails, birth-date components, addresses, country names, bios, post text, and comments |
| `flask` | `>=3.1.3` | `3.1.3` | Development HTTP server and JSON welcome, table-count, user-list, post-list, and profile-lookup responses |
| `psutil` | `>=7.2.2` | `7.2.2` | Host CPU count, total RAM, and root-filesystem capacity for `GET /` |
| `pycountry` | `>=26.2.16` | `26.2.16` | Look up generated country names and obtain ISO 3166-1 alpha-3 country codes |
| `python-dotenv` | `>=1.2.4` | `1.2.4` | Load configuration from `.env` |

Standard-library modules provide filesystem access, SQLite connections, cryptographically strong random selection, timestamps, and time-zone conversion.

## Installation and quick start

Run the following commands from the repository root.

### 1. Install dependencies

With uv installed:

```bash
uv sync --locked
```

If the selected interpreter is not available, install it with uv first:

```bash
uv python install 3.15
```

Then rerun `uv sync --locked`. The `--locked` option requires the lockfile to remain consistent with the project metadata rather than silently updating it.

You can check the selected Python interpreter, linked SQLite version, and time-zone availability with:

```bash
uv run --locked python - <<'PY'
import sqlite3
import sys
from zoneinfo import ZoneInfo

print("Python:", sys.version)
print("SQLite:", sqlite3.sqlite_version)
print("Time zone:", ZoneInfo("Asia/Kolkata"))
PY
```

### 2. Configure the environment

**If `.env` does not already exist**, copy the example file:

```bash
cp .env.example .env
```

Its settings are:

```dotenv
USERS_COUNT=5000
FOLLOWERS_COUNT=4000
POSTS_COUNT=20000
LIKES_COUNT=1000000
COMMENTS_COUNT=100000
```

These values match both `.env.example` and the fallback defaults in `createdummyrecords.py`. Spaces around `=` in the example file are accepted by `python-dotenv`. `USERS_COUNT` controls account/profile generation; `FOLLOWERS_COUNT` controls follow-generation **attempts**, not a guaranteed number of rows. `POSTS_COUNT` and `COMMENTS_COUNT` control how many post and comment records are generated. `LIKES_COUNT` is the **total reaction target**, including both `Like` and `Dislike` rows, not a per-user or per-post count. The generator retries duplicate samples until it inserts `min(LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` unique pairs. These values produce **1,000,000 reaction rows** out of 100,000,000 possible pairs and **100,000 comments** after a successful fresh run. Use positive user and post counts for the full pipeline; follow, reaction, and comment counts may be zero. `app.py` does not load `.env` or read these counts.

If you already have a `.env` from an older version, update its counts to the defaults above or keep your own overrides. Add `LIKES_COUNT=1000000` if it is missing; when omitted, it defaults to `1000000` rather than automatically requesting every possible reaction pair. Set `LIKES_COUNT` to at least `USERS_COUNT × POSTS_COUNT` to generate the full matrix.

The default dataset includes 5,000 Argon2 password hashes and 1,000,000 reaction inserts, so the generation command can take noticeable time. For a faster first run, use the [smaller trial dataset](#optional-use-a-smaller-trial-dataset) below; its counts intentionally override these defaults. Flask starts only when you run the separate server command.

### 3. Prepare storage and preserve existing data

First ensure both database parent directories exist:

```bash
mkdir -p database log
```

This is required on a fresh checkout because the Python code does not create directories. The `log/` directory also contains the logging helper; do not remove it.

If either database already exists and contains data or logs you want to keep, copy it before running `createdummyrecords.py`. For example, with the Flask server stopped, database connections closed, and backup filenames that do not already exist, run the applicable commands for the files you have:

```bash
cp database/DummySocialMedia.db database/DummySocialMedia.backup.db
cp log/ServerLog.db log/ServerLog.backup.db
```

Skip the copy command for any file that does not exist. Both `*.db` backups are also ignored by Git.

### 4. Generate the dataset

> **Destructive operation:** this command replaces both `database/DummySocialMedia.db` and `log/ServerLog.db` if they exist.

```bash
uv run --locked createdummyrecords.py
```

Alternatively, execute the generator as a module from the repository root:

```bash
uv run --locked python -m createdummyrecords
```

Both generator commands perform the same destructive reset and generation sequence, then exit without starting a server. Do not run generation while `app.py` or another process is using either database. Before continuing, inspect the entire console output and run the [read-only validation command](#read-only-python-inspection); the script continues after errors and does not reliably signal failure with its exit status.

> [!CAUTION]
> Neither executable script has a command-line argument parser, help mode, or dry-run mode. `uv run --locked createdummyrecords.py --help` or `--dry-run` still runs generation and can delete both databases; `app.py` ignores those flags and starts the server. Configure generation counts through `.env` or process environment variables, or use the separate-database examples below.

With the example configuration and no existing database, a successful run prints:

```text
SUCCESS - Table Created Successfully
SUCCESS - 5000 User(s) Generated And Inserted Successfully
SUCCESS - <actual-follow-count> Follower(s) Generated And Inserted Successfully
SUCCESS - 20000 Post(s) Generated And Inserted Successfully
SUCCESS - 1000000 Post Like(s) Generated And Inserted Successfully
SUCCESS - 100000 Comment(s) Generated And Inserted Successfully
SUCCESS - Dummy Records Created Successfully
```

`<actual-follow-count>` is a placeholder for the number of inserted follow pairs. Duplicate samples are skipped, so this may be less than `FOLLOWERS_COUNT`. Existing environment variables or a different `.env` can also change the counts.

No Flask startup messages follow this command. If either database already existed, its removal is reported before schema creation and generation; when both existed, the messages are:

```text
SUCCESS - Existing Database File Removed: "DummySocialMedia.db"
SUCCESS - Existing Log Database File Removed: "ServerLog.db"
```

The resulting social-media database contains six application tables, and `log/ServerLog.db` contains the separate `server_log` table. With the example configuration, a successful fresh run inserts 5,000 accounts and 5,000 profiles, up to 4,000 follows, 20,000 posts, 1,000,000 reactions, and 100,000 comments. The message `Post Like(s)` counts both `Like` and `Dislike` rows. Each generator execution attempts to replace both database files; server restarts do not. A failed reset can leave either existing file in place. See [Inspecting and validating the database](#inspecting-and-validating-the-database) for read-only checks.

### 5. Start the API against the generated databases

```bash
uv run --locked app.py
```

Alternatively, run `uv run --locked python -m app` from the repository root. These server commands do not generate data, load the generation counts, reset files, or initialize tables. Restarting the server reuses the existing dataset and appends to the existing request log.

Visit `http://127.0.0.1:5000/` for the welcome message and host system information, `/database` for table counts, `/api/users` for up to 10 four-field user summaries, or `/api/posts` for up to 10 posts with author names, titles, and bodies. Append `?records=25` to either list endpoint to request more; neither supports HTTP field selection. Use `/api/profile?userid=<user-id>` for one profile; obtain a generated ID with the [read-only profile lookup query](#get-apiprofile--profile-lookup-by-user-id), since `/api/users` omits IDs. Each handled GET attempts to append a row to `log/ServerLog.db`. Press **Ctrl+C** to stop the server.

### Optional: use a smaller trial dataset

For a quicker first run on a POSIX shell, override all five counts for that command without editing `.env`:

```bash
USERS_COUNT=5 FOLLOWERS_COUNT=6 POSTS_COUNT=3 LIKES_COUNT=10 COMMENTS_COUNT=8 uv run --locked createdummyrecords.py
```

A successful run produces 5 accounts, 5 profiles, up to 6 follows, 3 posts, 10 reactions, and 8 comments, then exits. These process environment values take precedence over `.env`. Validate the result and run `uv run --locked app.py` separately to serve this dataset; putting the count overrides on the server command has no effect.

> [!WARNING]
> A smaller run still **attempts to replace both `database/DummySocialMedia.db` and `log/ServerLog.db`**. It is not a dry run. To preserve both files, use separate database paths as shown below.

### Alternative: generate records without starting Flask

The standard `uv run --locked createdummyrecords.py` command already generates records without starting Flask. There is no importable `create_dummy_records()` function and no command-line option for custom paths. For custom database paths, reliable stop-on-error behavior, and a run that preserves both application databases, use the [separate-dataset example](#alternative-generate-a-separate-dataset-programmatically) below.

### Alternative: initialize a separate database programmatically

Unlike running `createdummyrecords.py`, calling `db_table_create()` does **not** delete an existing database or generate any records. It requires both a social-media database path and a log database path; the caller must create both parent directories first.

```python
from pathlib import Path

from createrecords.dbtablecreate import db_table_create

database_path = Path("database/schema_preview.db")
log_database_path = Path("log/schema_preview_log.db")
database_path.parent.mkdir(parents=True, exist_ok=True)
log_database_path.parent.mkdir(parents=True, exist_ok=True)

result = db_table_create(
    dummy_database_file_path=str(database_path),
    log_database_file_path=str(log_database_path),
)
print(result)

if result["status"] == "ERROR":
    raise RuntimeError(result["message"])
```

The initializer uses `CREATE TABLE IF NOT EXISTS`. It creates `server_log` in the log database first, then the six social-media tables in the other database, but **does not migrate, validate, or replace existing table definitions**. Use distinct files for these two schemas.

> [!CAUTION]
> An older `profiles` table will not gain `user_birth_date` or `user_country_code`, nor will its existing defaults change, just by calling `db_table_create()` again. The current user generator inserts `user_country_code`, so it can fail against an older schema after committing account rows. For experiments, choose fresh database paths. To preserve and upgrade existing data, back up both files and perform a separate migration. Running `createdummyrecords.py` recreates the schema by deleting the databases, not by migrating them; starting `app.py` does neither.

### Alternative: generate a separate dataset programmatically

Copy the complete command below into a POSIX shell from the repository root. It generates a small dataset in `database/sample_social_media.db` and initializes `log/sample_server_log.db`, leaving `database/DummySocialMedia.db` and `log/ServerLog.db` untouched. It refuses to reuse either sample file because not all generators support safe reruns. On other shells, save the Python code between the `PY` markers to a file in the repository root and execute it with `uv run --locked <filename>.py`.

```bash
uv run --locked python - <<'PY'
from pathlib import Path

from createrecords.commentsgenerator import comments_generator
from createrecords.dbtablecreate import db_table_create
from createrecords.followersgeneration import followers_generation
from createrecords.postlikes import post_likes
from createrecords.postsgenerator import posts_generator
from createrecords.usersgenerator import users_generator

database_path = Path("database/sample_social_media.db")
log_database_path = Path("log/sample_server_log.db")
for path in (database_path, log_database_path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"Choose a new database path: {path}")

stages = (
    (db_table_create, {"log_database_file_path": str(log_database_path)}),
    (users_generator, {"user_count": 5}),
    (followers_generation, {"followers_count": 6}),
    (posts_generator, {"post_count": 3}),
    (post_likes, {"likes_count": 10}),
    (comments_generator, {"comment_count": 8}),
)

for generator, options in stages:
    result = generator(dummy_database_file_path=str(database_path), **options)
    print(f'{result["status"]} - {result["message"]}')
    if result["status"] != "SUCCESS":
        raise RuntimeError(result)

print(f"Dataset saved to: {database_path.resolve()}")
print(f"Log schema saved to: {log_database_path.resolve()}")
PY
```

The sample database has the same 5-user/3-post/10-reaction/8-comment counts as the smaller generator run. Its log table remains empty unless you explicitly call `write_server_log()` with the sample log path; this example does not start Flask. Direct support-function calls do not perform the standalone script's database reset, and a failed stage can leave partial sample databases. Unlike that script, this example raises on the first failed stage. To inspect this sample with the commands below, substitute `sample_social_media.db` for `DummySocialMedia.db` and `sample_server_log.db` for `ServerLog.db`. Running `app.py` from the repository root still uses its fixed application database paths, not these sample paths.

## Configuration

The main block in `createdummyrecords.py` calls `load_dotenv()` with `<current-working-directory>/.env`, then reads the following environment variables. `app.py` does not load this file or read generation counts:

| Variable | Default | Parsing | Current effect |
| --- | --- | --- | --- |
| `USERS_COUNT` | `5000` | `int(...)` | Number of new account records; profiles are then generated for all account IDs |
| `FOLLOWERS_COUNT` | `4000` | `int(...)` | Number of random follow-generation attempts |
| `POSTS_COUNT` | `20000` | `int(...)` | Number of post records to generate |
| `LIKES_COUNT` | `1000000` | `int(...)` | Total unique reaction target (`Like` and `Dislike` combined), capped at `USERS_COUNT × POSTS_COUNT` on a fresh run |
| `COMMENTS_COUNT` | `100000` | `int(...)` | Number of comment records to generate |

All five counts are parsed sequentially in one `try` block before database initialization. An invalid integer, including an invalid `LIKES_COUNT`, prints an `ERROR - [Create-Dummy-Records:S4]` diagnostic, but the script **continues to database deletion and later stages**. Counts assigned before the failure can still be used, while unassigned counts cause further errors; there is no safe validation-only path. Existing process environment variables take precedence over `.env` under the default `load_dotenv()` behavior. A missing `.env` is not itself an error; process values and fallback defaults still apply. `.env.example` provides 5,000 users, 4,000 follow attempts, 20,000 posts, 1,000,000 reactions, and 100,000 comments. No positive-range validation is implemented. For a successful full pipeline, use `USERS_COUNT > 0`, `POSTS_COUNT > 0`, `FOLLOWERS_COUNT >= 0`, `LIKES_COUNT >= 0`, and `COMMENTS_COUNT >= 0`. Use at least two users for meaningful follows; one user produces no follows. Validate configuration and back up both databases before executing the generator.

Zero or negative user/post counts do not provide a supported schema-only mode for `createdummyrecords.py`: the post generator requires users even when asked to generate zero posts, and the reaction and comment generators require existing posts and users. With no users, positive follow attempts fail even earlier. `LIKES_COUNT=0` and `COMMENTS_COUNT=0` skip their respective inserts, but both generators still check their user/post prerequisites. Negative follow/reaction/comment counts are not rejected; they make no insert attempts. For schema-only initialization, call `db_table_create()` directly as shown above.

Other settings are currently defined in code:

| Setting | Current value or behavior |
| --- | --- |
| Database location | Both executable scripts use `<current-working-directory>/database/DummySocialMedia.db`; support functions accept an explicit path |
| Database reset policy | `createdummyrecords.py` attempts to delete both existing database files on every execution; `app.py` never resets them; parent directories must already exist |
| Request-log database location | Both scripts use `<current-working-directory>/log/ServerLog.db`; `db_table_create()` and `write_server_log()` accept an explicit log path |
| Request-log retention | Server restarts preserve existing logs; a successful generator reset deletes them; no rotation or retention limit |
| Home system information | Logical CPU count, total RAM, total root-filesystem capacity, and OS platform string, collected for each `GET /` |
| Flask bind address and port | `0.0.0.0:5000` (all network interfaces); use `http://127.0.0.1:5000/` locally |
| Flask debug and reloader settings | `debug=True`, `use_reloader=False` |
| User-detail response limit | `/api/users` defaults to `10`; override with the `records` query parameter, which is parsed with `int()` |
| User-detail response fields | Always `user_first_name`, `user_country_code`, `user_city`, and `user_bio` over HTTP; `fields` is ignored; direct Python helper calls can select a subset |
| Post-detail response limit | `/api/posts` defaults to `10`; override with the `records` query parameter, which is parsed with `int()` |
| Post-detail response fields | Always `author`, `post_title`, and `post_body`; no `fields` selection |
| Profile lookup parameter | `/api/profile` requires a nonempty `userid`; its value is passed unchanged to the parameterized user-ID query |
| Profile lookup response | One top-level object with 9 profile fields, distinct from the four-field `/api/users` summary; an unmatched ID returns HTTP `200` with a default email and `Unknown` placeholders; `records` and `fields` are ignored |
| Post author response format | First and last names each use `(value or 'Unknown').title()` and are joined with a single space |
| Stored profile birth-date format | SQLite derives `profiles.user_birth_date` from the three birth-date components using `printf()` and fixed English month abbreviations, such as `15-Jun-1995` |
| Profile birth-date response format | Only the profile helper reconstructs `user_birth_date` from the three stored components with `strftime('%d-%b-%Y')`, rather than selecting the generated column; month abbreviations depend on the process locale; `/api/users` does not return a birth date |
| Generated profile country code | `pycountry.countries.lookup(generated_country).alpha_3`; if country generation or lookup fails, both `user_country` and `user_country_code` are set to `'Unknown'` |
| Profile text defaults | `user_first_name`, `user_last_name`, `user_address`, `user_city`, `user_country`, `user_country_code`, and `user_bio` default to `'Unknown'` in the schema |
| Account email default | `users.user_email` defaults to `'default@default.com'` in the schema; the generator supplies a Faker email |
| Post text defaults | `post_title` and `post_body` default to `'Unknown'`; the generator and post helper also use this fallback for empty text |
| Generated timestamp time zone | `Asia/Kolkata`; ISO 8601 text with a `+05:30` offset |
| Generated user/post identifier format | 16 characters from uppercase ASCII letters, lowercase ASCII letters, and digits |
| Generated profile birth-year range | `1900`–`2024`, inclusive; the upper bound is hard-coded |
| Comment text generation | `Faker.text(max_nb_chars=300)` |
| Randomness | `secrets` for identifiers, verification/account status, follow pairs, post authors/visibility, reactions, and comment user/post selection; Faker for synthetic content |

There is no project-defined environment variable for either database path, random seed, time zone, Flask host, or Flask port. Support functions and database-backed API helpers accept a social-media database path directly; `db_table_create()` additionally requires a log database path. The user and post helpers both require a `records_limit` argument with no default. `get_users_route_function()` also accepts an optional `requested_fields` list (default `None`, meaning all four available fields). The HTTP list routes supply `10` when `records` is omitted; the user route supplies a hard-coded list of all four fields rather than reading `fields` from the query string. The post and profile helpers name their path parameter `database_file_path`, not `dummy_database_file_path`; `get_profile_route_function()` additionally requires `user_id`, supplied by the HTTP route's `userid` parameter. Both executable scripts derive their database paths from the **current working directory**, not their script locations. `createdummyrecords.py` also resolves `.env` there and provides no custom-path function or CLI. `app.py` passes the social-media database path to its four data-query helpers and the log path to the request logger. Its server settings are explicit `Flask.run()` arguments, not a CLI configuration interface.

## HTTP endpoints

After generating and validating the databases, start `app.py` and request any of the five routes from another terminal. Server startup itself does not verify that data generation succeeded:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/database
curl http://127.0.0.1:5000/api/users
curl 'http://127.0.0.1:5000/api/users?records=25'
curl http://127.0.0.1:5000/api/posts
curl 'http://127.0.0.1:5000/api/posts?records=25'
curl 'http://127.0.0.1:5000/api/profile?userid=AbCdEf123456GhIj'
```

Replace the illustrative `AbCdEf123456GhIj` value with a generated `users.user_id` for a matching profile. The [profile lookup section](#get-apiprofile--profile-lookup-by-user-id) includes a read-only query to obtain one; IDs change after regeneration.

| Method | Path | Successful response |
| --- | --- | --- |
| `GET` | `/` | HTTP `200` with a JSON welcome message and host system information |
| `GET` | `/database` | HTTP `200` with JSON row counts for all six application tables |
| `GET` | `/api/users` | HTTP `200` with up to 10 four-field user summaries; `records` overrides the limit and `fields` is ignored |
| `GET` | `/api/posts` | HTTP `200` with up to 10 posts joined with profile names; each record contains `author`, `post_title`, and `post_body`, and `records` overrides the limit |
| `GET` | `/api/profile?userid=<user-id>` | HTTP `200` with a top-level 9-field profile object; an unmatched nonempty ID returns a default email and `Unknown` placeholders; missing or empty `userid` returns HTTP `400` |

### `GET /` — welcome message and system information

`app.py` calls `get_home_route_function()` from `apiendpoint/gethomeroute.py` and returns its `message` and `system_info`. Illustrative response:

```json
{
  "message": "Welcome To Social Media Data Generation API",
  "system_info": {
    "cpu_count": 8,
    "total_ram": "16.00 GB",
    "total_storage": "512.00 GB",
    "os": "Linux-6.12.0-x86_64-with-glibc2.40"
  }
}
```

The system values describe the machine running Flask, not the requesting client or the synthetic dataset, and vary by host. They are collected on each request:

| Field | Source and format |
| --- | --- |
| `cpu_count` | `psutil.cpu_count()`; logical CPU count, or JSON `null` if undetermined |
| `total_ram` | `psutil.virtual_memory().total / 1024**3`, formatted to two decimal places with a `GB` suffix |
| `total_storage` | `psutil.disk_usage('/').total / 1024**3`, formatted to two decimal places with a `GB` suffix; total capacity of the root filesystem, not free space or the sum of all disks |
| `os` | `platform.platform()` string |

The `GB`-labelled values use binary division (`1024**3`, technically GiB). The helper also returns internal `status`, `file_name`, and `step` metadata, but those fields are **not** included in the HTTP body. It does not query the social-media database, return generated records, trigger regeneration, or validate the dataset. The route handler separately writes to the request-log database. Missing `psutil` or failures while collecting system information produce the usual message-only HTTP `500` response.

### `GET /database` — table row counts

`app.py` calls `get_database_route_function(dummy_database_file_path)` from `apiendpoint/getdatabaseroute.py`. The helper opens the configured SQLite file, runs `SELECT COUNT(*)` for `users`, `profiles`, `follows`, `posts`, `likes`, and `comments`, converts each count with `int(count or 0)`, closes the connection on success, and returns the counts in its internal `message` field. The route exposes that dictionary under **`records`**:

```json
{
  "records": {
    "users": 5000,
    "profiles": 5000,
    "follows": 3999,
    "posts": 20000,
    "likes": 1000000,
    "comments": 100000
  }
}
```

This is an illustrative response for the example configuration; the follow count varies and is at most `4000`. The endpoint reports the current database contents, which can differ from `.env` if you have not regenerated after changing counts. Despite the `records` key, the values are **integer row counts**, not lists of account, profile, follow, post, reaction, or comment records. The endpoint accepts no filtering, pagination, or table-selection parameters, performs no regeneration, and runs fresh count queries on every request. Use [`GET /api/users`](#get-apiusers--user-details) for account/profile details, [`GET /api/posts`](#get-apiposts--post-details) for post details, or the [SQLite queries and export example](#queries-for-the-current-schema) for other record types and custom fields.

You can also call the helper without starting Flask or regenerating data:

```python
from apiendpoint.getdatabaseroute import get_database_route_function

result = get_database_route_function(
    dummy_database_file_path="database/DummySocialMedia.db",
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Unlike the read-only inspection examples below, this helper uses an ordinary `sqlite3.connect()` call. If the selected file is missing but its parent exists, SQLite can create an empty file before the count query returns an error. It does not create missing tables or check database integrity.

### `GET /api/users` — user details

`app.py` reads `records` from the query string (default `"10"`), converts it with `int()`, and calls `get_users_route_function(dummy_database_file_path, records_limit, requested_fields)` from `apiendpoint/getusersroute.py` with this hard-coded field list:

```python
["user_first_name", "user_country_code", "user_city", "user_bio"]
```

The helper validates the list before connecting to SQLite, joins `users` and `profiles` on `user_id`, applies a parameterized SQL `LIMIT ?`, fetches the four selected columns, and closes the connection on success. Each value is converted with `str(value or 'Unknown')`. It does **not** query or reconstruct birth dates. The list is returned in the helper's internal `message` field and exposed by the route under **`records`**:

```json
{
  "records": [
    {
      "user_first_name": "Jane",
      "user_country_code": "USA",
      "user_city": "Example City",
      "user_bio": "Fictional profile text."
    }
  ]
}
```

This example shows one fictional record, not the complete response. A successful fresh run with `USERS_COUNT=5000` returns 10 records for `/api/users`, or up to 25 for `/api/users?records=25`. Every HTTP record contains exactly these four fields:

| Field | Source | JSON value |
| --- | --- | --- |
| `user_first_name` | `profiles.user_first_name` | String |
| `user_country_code` | `profiles.user_country_code` | String; ISO 3166-1 alpha-3 code when country lookup succeeds, otherwise `"Unknown"` |
| `user_city` | `profiles.user_city` | String |
| `user_bio` | `profiles.user_bio` | String |

SQL `NULL` or empty strings in any of these selected fields become `"Unknown"`, not JSON `null` or the literal string `"None"`. The response does **not** include last names, emails, usernames, birth dates or date components, street addresses, country names, internal row IDs, `user_id`, password hashes, verification/account status, or timestamps. Use [`/api/profile`](#get-apiprofile--profile-lookup-by-user-id) for the nine-field profile by user ID, or SQLite for additional fields. The inner join omits accounts without a matching profile. If the tables exist but there are no matching rows, the route returns HTTP `200` with `{"records": []}`; missing tables instead produce an error.

#### The `records` query parameter

| Request | Current behavior |
| --- | --- |
| `/api/users` | Returns at most 10 matching records |
| `/api/users?records=25` | Returns at most 25 matching records; fewer if the join has fewer rows |
| `/api/users?records=0` | Returns HTTP `200` with `{"records": []}` when the required tables exist |
| `/api/users?records=-1` | Returns all matching records because SQLite treats a negative `LIMIT` as unlimited |
| `/api/users?records=abc`, `?records=1.5`, or `?records=` | Returns HTTP `400` because the value cannot be parsed by `int()` |

Only integer parsing is validated for `records`; there is **no positive-range check or maximum result limit**. Any negative integer that SQLite can bind disables the limit, and a large positive limit can also return the full dataset. The limit does not guarantee that many records exist. There is no row filtering, offset/page/cursor pagination, user-ID lookup, or explicit sort order, so the endpoint does not provide stable pages. Query parameters other than `records`, including `fields`, are ignored by the response logic but included in the request-log attempt.

#### The `fields` query parameter

**HTTP field selection is not supported.** `app.py` does not read or validate `fields`; it always requests all four summary fields from the helper. For example:

```bash
curl 'http://127.0.0.1:5000/api/users?records=1&fields=user_first_name'
```

This still returns a record with `user_first_name`, `user_country_code`, `user_city`, and `user_bio`, not just `user_first_name`.

| Request | Current behavior |
| --- | --- |
| `/api/users` or `/api/users?fields=` | Returns all four summary fields per matching record |
| `/api/users?fields=user_first_name` | Ignores `fields` and returns all four summary fields |
| `/api/users?fields=,` or `/api/users?fields=%20` | Ignores `fields`; does not return empty objects |
| `/api/users?fields=user_id`, `/api/users?fields=user_email`, or `/api/users?fields=*` | Ignores the unsupported names; they do not cause field-validation errors over HTTP |

Field selection remains available **only through direct Python calls** to the helper, using `requested_fields`. Its default field list comes from a set, so default key order is not guaranteed; Flask may sort JSON keys during serialization, and clients should use names rather than rely on key order.

The route does not regenerate data or enforce account status, authentication, or access-control rules. `/api/posts` returns post details, and [`/api/profile`](#get-apiprofile--profile-lookup-by-user-id) looks up a single profile by user ID. There are no follow, reaction, or comment HTTP endpoints.

You can also call the helper without starting Flask or regenerating data:

```python
from apiendpoint.getusersroute import get_users_route_function

result = get_users_route_function(
    dummy_database_file_path="database/DummySocialMedia.db",
    records_limit=10,
    requested_fields=["user_first_name", "user_country_code"],
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

The direct helper requires `dummy_database_file_path` and `records_limit`; it does not supply the HTTP record-limit default or parse a query string. For direct calls, pass an integer `records_limit`; the same SQLite zero/negative-limit behavior applies. Omit `requested_fields` or pass `None` for all four fields, pass a list of exact, case-sensitive names for a subset, or pass `[]` for an empty dictionary per matching row. Duplicates are removed while retaining the first occurrence. The helper does not split comma-separated strings or trim field names.

Names outside the four-field set, including `user_id`, `user_email`, and `user_birth_date`, return an `ERROR` at helper step `"3"` **before any database connection**. There are no aliases or wildcard support. Selecting a subset happens after the fixed four-column query and full summary construction; it does not reduce SQL query work. These direct-call behaviors are not exposed by the current HTTP route.

Like `get_database_route_function()`, this helper uses an ordinary SQLite connection rather than read-only mode. A missing database file can be created empty if its parent directory exists; the helper then returns an error because the required tables are absent. It does not create tables, insert records, or check database integrity.

### `GET /api/posts` — post details

`app.py` reads `records` from the query string (default `"10"`), converts it with `int()`, and calls `get_post_route_function(database_file_path, records_limit)` from `apiendpoint/getpostroute.py`. The helper joins `posts` and `profiles` on `user_id`, applies a parameterized SQL `LIMIT ?`, fetches the selected rows, and closes the connection on success. It returns the detail list in its internal `message` field; the route exposes it under **`records`**:

```json
{
  "records": [
    {
      "author": "Jane Doe",
      "post_title": "An illustrative fictional post title",
      "post_body": "First fictional paragraph.\n\nSecond fictional paragraph.\n\nThird fictional paragraph."
    }
  ]
}
```

This is an illustrative single record, not the complete default response or a full-length generated post. With the example configuration and successful fresh generation, `/api/posts` returns 10 of the 20,000 generated posts. Every record contains exactly these three string-valued fields:

| Field | Source and formatting |
| --- | --- |
| `author` | `profiles.user_first_name` and `profiles.user_last_name`, each formatted with `(value or 'Unknown').title()`, then joined with a single space |
| `post_title` | `str(posts.post_title or 'Unknown')` |
| `post_body` | `str(posts.post_body or 'Unknown')`; generated paragraphs are separated by two newline characters, escaped as `\n\n` in JSON |

The author is a formatted display name, not `profiles.user_name` or a unique identifier. Title-casing can alter manually stored capitalization; an SQL `NULL` or empty last name becomes `"Unknown"`, so the author may be `"Jane Unknown"`. Empty or SQL `NULL` titles/bodies also become `"Unknown"`. The response does **not** include `post_id`, `user_id`, `post_visibility`, creation timestamps, reaction counts, or comments. Use SQLite directly for those fields and relationships.

#### The `records` query parameter

```bash
curl 'http://127.0.0.1:5000/api/posts?records=25'
```

| Request | Current behavior |
| --- | --- |
| `/api/posts` | Returns at most 10 matching posts |
| `/api/posts?records=25` | Returns at most 25 matching posts; fewer if the join has fewer rows |
| `/api/posts?records=0` | Returns HTTP `200` with `{"records": []}` when the required tables exist |
| `/api/posts?records=-1` | Returns all matching posts because SQLite treats a negative `LIMIT` as unlimited |
| `/api/posts?records=abc`, `?records=1.5`, or `?records=` | Returns HTTP `400` with `Invalid "records" Parameter; It Must Be An Integer.` |
| `/api/posts?fields=post_title` | Ignores `fields` and still returns all three fields per matching post |

As with `/api/users`, only integer parsing is validated: there is **no positive-range check or maximum result limit**, and integers outside SQLite's supported binding range can produce HTTP `500`. There is no `fields` selection, author/post-ID lookup, visibility filter, explicit sort order, or offset/page/cursor pagination. Query parameters other than `records` are ignored by the response logic, although they are included in the request-log attempt.

The inner join omits posts without a matching profile. If both required tables exist but there are no matching rows, the route returns HTTP `200` with `{"records": []}`; missing tables instead produce HTTP `500`. It does not regenerate data, enforce account status or post visibility, or authenticate callers. Posts marked `'private'` or `'followers'` can therefore be returned just like public posts.

You can also call the helper without starting Flask or regenerating data:

```python
from apiendpoint.getpostroute import get_post_route_function

result = get_post_route_function(
    database_file_path="database/DummySocialMedia.db",
    records_limit=10,
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required; the default limit of `10` belongs to the HTTP route, not the helper. Use the keyword **`database_file_path`**, not `dummy_database_file_path`, and pass an integer `records_limit`. Direct helper calls do not log requests. Like the other database-backed helpers, this function uses an ordinary SQLite connection rather than read-only mode: a missing file can be created empty if its parent exists, then the query fails because the tables are absent. It does not initialize tables or check database integrity.

### `GET /api/profile` — profile lookup by user ID

`app.py` reads the required `userid` query parameter and calls `get_profile_route_function(database_file_path, user_id)` from `apiendpoint/getprofileroute.py`. The helper joins `users` and `profiles` on `user_id`, applies `WHERE u.user_id = ?` with a bound parameter, fetches one row, and closes the connection on success. It returns a 9-field dictionary in its internal `message` field. The route serializes that dictionary **directly as the top-level JSON object**, without a `records` or `message` wrapper:

```bash
curl 'http://127.0.0.1:5000/api/profile?userid=AbCdEf123456GhIj'
```

Replace the illustrative ID above with an actual `users.user_id` from the current dataset. For a matching profile, an illustrative HTTP `200` response is:

```json
{
  "user_email": "jane.doe@example.com",
  "user_first_name": "Jane",
  "user_last_name": "Doe",
  "user_name": "janedoe",
  "user_birth_date": "15-Jun-1995",
  "user_address": "123 Example Street",
  "user_city": "Example City",
  "user_country": "Example Country",
  "user_bio": "Fictional profile text."
}
```

These 9 fields are distinct from the four-field [`/api/users`](#get-apiusers--user-details) summary and are always returned together:

| Field | Source and fallback |
| --- | --- |
| `user_email` | `users.user_email`; SQL `NULL` or an empty string becomes `"default@default.com"` |
| `user_first_name` | `profiles.user_first_name`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_last_name` | `profiles.user_last_name`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_name` | SQLite-generated `profiles.user_name`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_birth_date` | Reconstructed from `profiles.user_birth_day`, `user_birth_month`, and `user_birth_year`; formatted as `DD-Mon-YYYY` for a matching row |
| `user_address` | `profiles.user_address`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_city` | `profiles.user_city`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_country` | `profiles.user_country`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_bio` | `profiles.user_bio`; SQL `NULL` or an empty string becomes `"Unknown"` |

Non-date values are converted with `str(value or fallback)`. The date is reconstructed with `datetime(...).strftime('%d-%b-%Y')`, whose abbreviated month name depends on the process locale; the helper does not select the stored generated `profiles.user_birth_date` column. For a matching row, invalid date components still return an error rather than a placeholder. The response omits `user_country_code`, `user_id`, password hashes, account/verification status, timestamps, and separate birth-date components.

#### The `userid` query parameter

| Request | Current behavior |
| --- | --- |
| `/api/profile?userid=<existing-user-id>` | Returns HTTP `200` with the matching joined account/profile object |
| `/api/profile` or `/api/profile?userid=` | Returns HTTP `400` with `Missing userid Parameter; Provide A Valid User Identifier.` before calling the helper |
| `/api/profile?userid=<unmatched-user-id>` | Returns HTTP `200` with `user_email` set to `"default@default.com"` and the other 8 values set to `"Unknown"`; **not** HTTP `404` or an empty list |
| `/api/profile?userid=abc` or `/api/profile?userid=%20` | Accepts the nonempty value without length/format validation or whitespace trimming; returns the placeholder object when no row matches |
| `/api/profile?user_id=<existing-user-id>` | Returns HTTP `400`; the HTTP parameter name is exactly `userid`, not `user_id` |
| `/api/profile?userid=<existing-user-id>&records=0&fields=user_name` | Ignores `records` and `fields` and still returns all 9 fields for that user |

An unmatched ID returns this complete HTTP `200` body:

```json
{
  "user_email": "default@default.com",
  "user_first_name": "Unknown",
  "user_last_name": "Unknown",
  "user_name": "Unknown",
  "user_birth_date": "Unknown",
  "user_address": "Unknown",
  "user_city": "Unknown",
  "user_country": "Unknown",
  "user_bio": "Unknown"
}
```

Only presence and nonemptiness are checked by the route; it does not validate the generated 16-character ID format. Matching uses the stored user ID, not the generated username or email. The inner join means an account without a matching profile also returns the placeholder object. Database/query errors return HTTP `500`, and an invalid calendar date in a matching profile fails during response construction at helper step `"4"`. The route does not regenerate data, authenticate callers, or filter by account status. Query parameters other than `userid` are ignored by the lookup logic but included in the request-log attempt.

#### Obtain an ID from the current dataset

Neither `/api/users` nor `/api/profile` returns `user_id`. After successful generation, run this read-only query from the repository root, in another terminal if Flask is running:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
database_uri = f"{database_path.as_uri()}?mode=ro"
with closing(sqlite3.connect(database_uri, uri=True)) as connection:
    row = connection.execute("""
        SELECT u.user_id
        FROM users AS u
        JOIN profiles AS p ON p.user_id = u.user_id
        ORDER BY u.id
        LIMIT 1
    """).fetchone()
if row is None:
    raise SystemExit("No account with a matching profile was found.")
print(row[0])
PY
```

Copy the printed ID into the `userid` parameter in the curl example. Regeneration replaces the dataset and generates new IDs, so an ID from a previous run may no longer match. The read-only connection refuses to create a missing database file.

#### Call the helper directly

You can query an existing database without starting Flask or regenerating data:

```python
from apiendpoint.getprofileroute import get_profile_route_function

result = get_profile_route_function(
    database_file_path="database/DummySocialMedia.db",
    user_id="AbCdEf123456GhIj",  # Replace with an ID from the current dataset.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required. The Python keyword is **`user_id`**, whereas the HTTP query parameter is **`userid`**; use **`database_file_path`**, not `dummy_database_file_path`. The helper itself does not perform the route's missing/empty-ID validation: passing an unmatched value, including an empty string, returns `SUCCESS` with the default email and 8 `Unknown` strings in `message`. Direct helper calls do not write request logs.

Like the other database-backed helpers, it uses an ordinary SQLite connection rather than read-only mode. A missing file can be created empty if its parent exists, then the query fails because `users` and `profiles` are absent. It does not create tables or check database integrity.

### HTTP errors and server settings

Both `/api/users` and `/api/posts` return HTTP `400` before calling their helpers when `records` cannot be parsed as an integer:

```json
{
  "message": "Invalid \"records\" Parameter; It Must Be An Integer."
}
```

Neither list route validates the `fields` query parameter; it is ignored, so even unsupported names do not produce an HTTP field-validation error. The user helper can return `Invalid field(s): ['user_id']` for an invalid `requested_fields` list in a direct Python call, but the HTTP route supplies its own valid, fixed list.

The profile route returns HTTP `400` before calling its helper when `userid` is missing or empty:

```json
{
  "message": "Missing userid Parameter; Provide A Valid User Identifier."
}
```

All five routes return HTTP `500` with `{"message": "<error text>"}` when their helper reports `ERROR` or a route exception occurs. Reported helper errors and caught exceptions print component/step diagnostics to the server console; the explicit HTTP `400` parameter-validation responses do not print those diagnostics. An unexpected helper status produces HTTP `500` with `{"message": "Unknown Status"}`. Error responses contain no `status`, `file_name`, `step`, or `records` fields. An unmatched profile ID is a successful placeholder HTTP `200` response, not an error.

For example, a missing `users` table makes `/database` or `/api/users` return:

```json
{
  "message": "no such table: users"
}
```

The application uses Flask's **development server**, with debug mode enabled and the automatic reloader disabled. Restarting `app.py` reuses both existing database files; it does not run generation or reset logs. The server binds to all interfaces; keep it restricted to a trusted local development environment and do not expose the debugger to untrusted networks.

## Request logging

`db_table_create(dummy_database_file_path, log_database_file_path)` initializes `server_log` in the separate log database before creating the six social-media tables. `app.py` uses `log/ServerLog.db` and calls `write_server_log()` before returning each explicitly handled response from `/`, `/database`, `/api/users`, `/api/posts`, and `/api/profile`, including HTTP `400` validation failures and HTTP `500` errors. An unmatched profile lookup is logged with status `200`; missing/empty `userid` is logged with status `400`.

### Recorded metadata

| Column | Value written by `app.py` or the logging helper |
| --- | --- |
| `id` | SQLite `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `method` | `request.method`; schema allows only `GET` or `POST` |
| `endpoint` | `request.path`, such as `/api/users`, `/api/posts`, or `/api/profile` |
| `parameter` | `urlencode(request.args)`, without a leading `?`; an empty string when no query parameters are present |
| `status_code` | The route's response status; schema allows only `200`, `400`, or `500` |
| `client_ip` | `request.remote_addr`, or `'unknown'` if absent |
| `row_inserted_at` | Time-zone-aware ISO 8601 timestamp in `Asia/Kolkata` |

All columns except `id` are `NOT NULL`. The log table has no foreign keys or relationship to the synthetic accounts. The query string is re-encoded from parsed arguments, not stored as the original raw URL; repeated query keys are not preserved as a complete multi-value list. The client IP is the connection address seen by Flask; the application does not configure proxy-header handling.

### Retention and limitations

- **Logs survive server restarts but are removed by a successful generator reset:** `app.py` appends to the existing log database without resetting it. Running `createdummyrecords.py` attempts to delete both database files before schema initialization, including all request logs. The two deletions share one `try` block: failure deleting the social-media database skips deletion of the log database, and either existing file can survive a failed reset. Calling `db_table_create()` alone uses `CREATE TABLE IF NOT EXISTS` and preserves existing log rows; it is the standalone generator's reset, not the initializer, that removes them. There is no rotation, pruning, migration, or log-viewing HTTP endpoint.
- **Logging is synchronous:** each call opens a SQLite connection, inserts one row, commits, and closes the connection on success. It does not store response bodies, request bodies, headers, request duration, or startup/generation diagnostics.
- **Failures are not surfaced by the routes:** `write_server_log()` returns `None` on success or an `ERROR` dictionary on failure. `app.py` does not inspect this return value, so a returned logging error does not change the response or print a logging diagnostic. Missing logs do not necessarily mean the request failed.
- **This is not a complete access log:** Flask-generated responses outside these handlers, such as `404`, `405`, and automatic `OPTIONS`, are not logged here. Flask automatically permits `HEAD` for GET routes, but its logging attempt fails the table's method check. No POST route is registered even though the log schema permits `POST`.
- **No automatic initialization by the logger:** direct `write_server_log()` calls require an existing parent directory and `server_log` table. A missing file can be created empty by SQLite before insertion fails with `no such table: server_log`.
- **Treat logs as sensitive local data:** request parameters and client IP addresses are retained in plaintext. Avoid placing secrets in query strings and manage access and retention yourself.

### Read-only log inspection

After startup and at least one handled GET request, inspect recent entries from another terminal at the repository root:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

log_path = Path("log/ServerLog.db").resolve()
log_uri = f"{log_path.as_uri()}?mode=ro"
with closing(sqlite3.connect(log_uri, uri=True)) as connection:
    rows = connection.execute("""
        SELECT method, endpoint, parameter, status_code, client_ip, row_inserted_at
        FROM server_log
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()
    for row in rows:
        print(row)
PY
```

The read-only connection refuses to create a missing log file. For a direct logging call after initializing both schemas:

```python
from log.writeserverlog import write_server_log

result = write_server_log(
    log_database_file_path="log/ServerLog.db",
    request_method="GET",
    request_path="/api/users",
    request_parameter="records=1",
    response_status_code=200,
    client_ip="127.0.0.1",
)
if result is not None:
    raise RuntimeError(result["message"])
```

## Database Table Schema

The schema in `createrecords/dbtablecreate.py` separates account credentials from profile information and stores authorship directly on posts. The six tables below live in `DummySocialMedia.db`; the separate `ServerLog.db` contains the [`server_log` schema](#recorded-metadata) described above.

### Relationship model

```mermaid
erDiagram
    users ||..o| profiles : has
    users ||..o{ follows : follower
    users ||..o{ follows : following
    profiles ||..o{ posts : authors
    profiles ||..o{ likes : reacts
    profiles ||..o{ comments : writes
    posts ||..o{ likes : receives
    posts ||..o{ comments : receives
```

The dotted lines represent non-identifying relationships: each table has its own `id` primary key, separate from its foreign-key columns.

These are the **declared** relationships. Every foreign key specifies `ON DELETE CASCADE`, but the application does not enable `PRAGMA foreign_keys = ON` on its connections. Do not assume referential integrity or cascading deletion is enforced by the current code.

### Shared columns

Every social-media table includes:

| Column | Type | Definition |
| --- | --- | --- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT`; internal row identifier |
| `row_created_at` | `TEXT` | `NOT NULL` with no default; callers must supply an insertion timestamp |

All active record generators supply time-zone-aware ISO 8601 timestamps in `Asia/Kolkata`. The schema itself does not generate timestamps or validate their format. Manual inserts into any of the six social-media tables must include `row_created_at`; the separate log table instead requires `row_inserted_at`.

### `users` — accounts and credentials

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 16 characters |
| `user_email` | `TEXT` | Required; default `'default@default.com'`; must match `LIKE '%@%'`; not unique |
| `user_password_hash` | `TEXT` | Required, at most 100 characters |
| `user_is_verified` | `INTEGER` | Default `0`; allowed non-null values: `0`, `1` |
| `user_account_status` | `TEXT` | Default `'active'`; allowed non-null values: `'active'`, `'suspended'`, `'deleted'` |

The email check only verifies the presence of `@`; it is not comprehensive email validation, and duplicate emails are allowed. Verification and account-status fields have defaults and checks, but are not declared `NOT NULL`.

### `profiles` — public-facing profile information

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 16 characters; references `users.user_id` |
| `user_first_name` | `TEXT` | Required; default `'Unknown'` |
| `user_last_name` | `TEXT` | Optional; default `'Unknown'`; explicit SQL `NULL` is allowed |
| `user_name` | `TEXT` | Stored generated column; computed from first and last name |
| `user_birth_day` | `INTEGER` | Required; default `1`; range `1`–`31` |
| `user_birth_month` | `INTEGER` | Required; default `1`; range `1`–`12` |
| `user_birth_year` | `INTEGER` | Required; default `1900`; minimum `1900` |
| `user_birth_date` | `TEXT` | Stored generated column; formatted as `DD-Mon-YYYY` from the three components with fixed English month abbreviations |
| `user_address` | `TEXT` | Required; default `'Unknown'` |
| `user_city` | `TEXT` | Required; default `'Unknown'` |
| `user_country` | `TEXT` | Required; default `'Unknown'` |
| `user_country_code` | `TEXT` | Required; default `'Unknown'`; the generator supplies an ISO 3166-1 alpha-3 code when lookup succeeds |
| `user_bio` | `TEXT` | Required; default `'Unknown'` |

The generated username expression is:

```sql
lower(user_first_name || coalesce(user_last_name, ''))
```

There is no inserted separator between the two names, and no uniqueness constraint on the resulting `user_name`.

SQLite computes `user_birth_date` with `printf('%02d-%s-%04d', ...)`, using the day, a `CASE` mapping of months `1`–`12` to `Jan`–`Dec`, and the year. For example, components `15`, `6`, and `1995` produce `15-Jun-1995`. Both `user_name` and `user_birth_date` are **stored generated columns**: omit them from manual `INSERT` and `UPDATE` assignments and supply or update their source columns instead. SQLite recalculates the generated values when their source values change.

Birth-date checks validate individual components, not complete calendar dates. A manual date such as 31 February can be stored and formatted as `31-Feb-1995`, even though the profile helper rejects it during Python date reconstruction. The user-list helper does not select birth-date columns and is unaffected by such a date. There is no stored `user_age` column.

`user_country_code` is an ordinary writable text column, not a generated column or foreign key. The schema does not validate ISO membership, code length, or agreement with `user_country`; the generator performs the lookup in Python. Country codes are exposed by `/api/users`, but not by `/api/profile`.

### `follows` — directed follow relationships

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `follower_user_id` | `TEXT` | Required, exactly 16 characters; references `users.user_id` |
| `following_user_id` | `TEXT` | Required, exactly 16 characters; references `users.user_id` |

`UNIQUE (follower_user_id, following_user_id)` prevents duplicate directed follow pairs. The schema does not prohibit a user from following themselves, but the active follow generator excludes self-follows.

### `posts` — content and authorship

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, unique, exactly 16 characters |
| `user_id` | `TEXT` | Required, exactly 16 characters; references `profiles.user_id` |
| `post_title` | `TEXT` | Required; default `'Unknown'` |
| `post_body` | `TEXT` | Required; default `'Unknown'` |
| `post_visibility` | `TEXT` | Default `'public'`; allowed non-null values: `'public'`, `'followers'`, `'private'` |

The table also declares `UNIQUE (post_id, user_id)`. Authorship is represented by `posts.user_id`; there is no separate author-mapping table. Visibility is stored metadata, not an implemented access-control policy.

### `likes` — positive and negative reactions

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly 16 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly 16 characters; references `profiles.user_id` |
| `like_status` | `TEXT` | Required; exactly `'Like'` or `'Dislike'` |

`UNIQUE (post_id, user_id)` allows at most one reaction row per user–post pair. Both the schema and reaction generator use the case-sensitive values **`Like`** and **`Dislike`**.

### `comments` — post discussion

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly 16 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly 16 characters; references `profiles.user_id` |
| `comment_content` | `TEXT` | Required |

There is no unique user–post constraint on comments, so a user may have multiple comments on a post. `comments_generator()` populates this table after reactions are generated.

## Data-generation modules

> [!NOTE]
> All generators below target the six-table schema and are called by the main block in `createdummyrecords.py`. Accounts and profiles are generated together; posts store authorship directly, without a separate author-mapping generator. Counts and distributions describe successful calls on a fresh database unless otherwise stated.

### Accounts and profiles: `users_generator()`

The function runs in two phases.

**Accounts:** for each requested user, it generates a unique 16-character ID, checking for collisions in `users`; generates an email using `Faker()` with its default locale; hashes the **user ID itself** with Argon2; randomly selects verification status `0` or `1` and account status `'active'` or `'suspended'`; and supplies a `row_created_at` timestamp. The account insertion loop is then committed. The schema also permits `'deleted'`, but the generator does not select it.

**Profiles:** it fetches **all** IDs from `users`, then generates a first/last name, birth-date components, street address, city, country name/code, and bio for each. Birth years range from **1900 to 2024**, inclusive, with month lengths and leap years taken into account; there is no adult-age restriction or stored age. Bios use `Faker.text(max_nb_chars=200)` with newlines replaced by spaces. Each profile gets its own timestamp, and SQLite computes `user_name` from the two names and `user_birth_date` from the date components. Neither generated column is supplied in the insert. The profile insertion loop is committed separately.

For each profile, the function calls `Faker.country()` and resolves that name with `pycountry.countries.lookup(...).alpha_3`, storing the name and its three-letter ISO 3166-1 code together. If either country generation or lookup raises an exception, **both values become `'Unknown'`**, and profile generation continues without reporting that lookup failure. Successful lookups preserve the original Faker country name rather than replacing it with pycountry's canonical name. Names that pycountry cannot recognize therefore produce placeholders instead of a code. Empty generated first/last names, addresses, cities, country names/codes, and bios also fall back to `'Unknown'`. Street addresses and cities are generated independently and are not guaranteed to match the selected country.

The password hasher uses these parameters:

| Parameter | Value |
| --- | --- |
| `time_cost` | `3` |
| `memory_cost` | `65536` KiB, approximately 64 MiB |
| `parallelism` | `4` |
| `hash_len` | `32` bytes |
| `salt_len` | `16` bytes |

The default `PasswordHasher` algorithm is Argon2id. The resulting encoded hash is stored, not a plaintext password; however, its input is the publicly stored user ID, so this is **not a secure real-account credential design**.

**Rerun behavior:** this is not an upsert. On a fresh schema, one successful call creates the requested accounts and matching profiles. Calling it again on a populated database commits new accounts first, then attempts to create profiles for every account, including those already profiled. This can fail on `profiles.user_id` uniqueness and leave the newly committed accounts without profiles. The success message reports the requested user count, not an independent count of inserted profiles.

### Follow relationships: `followers_generation()`

The function loads all IDs from `users` and makes `followers_count` random-pair attempts. For each attempt, it:

1. Selects a follower using `secrets.choice()`.
2. Selects a different account to follow, excluding the follower from the candidate list.
3. Skips a pair already selected during the current call, without retrying that attempt.
4. Inserts the new pair into `follows` with a `row_created_at` timestamp.

The loop is committed once, and the success message reports the **actual inserted pair count**. `FOLLOWERS_COUNT` does not mean followers per user or a guaranteed total: for `U` users and `F` non-negative attempts, at most `min(F, U × (U - 1))` pairs can be inserted. Both directions of a pair may exist, and some accounts may receive no followers.

With zero users, positive attempts fail during random selection. With one user, every attempt is skipped because there is no other account to follow. Existing database pairs are not loaded into the in-memory set, so repeated direct calls can fail on the unique-pair constraint. Negative counts are not rejected; their loops make no attempts.

### Posts: `posts_generator()`

- Generates unique 16-character post IDs, checking for collisions in `posts`.
- Fetches all `user_id` values from the `users` table and returns an error if none exist.
- Assigns each post to a randomly selected `user_id`.
- Builds each title from **10–20 Faker words**, then capitalizes it; an empty result falls back to `'Unknown'`.
- Builds each body from **3–5 paragraphs**, each containing **50–100 Faker words**.
- Appends a period to each paragraph and separates paragraphs with two newline characters; an empty assembled body falls back to `'Unknown'`.
- Randomly selects `post_visibility` from `'public'`, `'followers'`, or `'private'`.
- Stores a time-zone-aware `Asia/Kolkata` ISO 8601 timestamp as `row_created_at`.
- Commits after the post insertion loop.

The text is random word-based content, not guaranteed to be semantically coherent. This function writes to the current `posts` table.

**Prerequisites and reruns:** it requires at least one row in `users`, even for `post_count=0`. It selects authors from `users`, while the declared foreign key references `profiles.user_id`; the normal pipeline creates matching profiles first, and direct callers should do the same. Repeated successful calls append new posts rather than replacing existing posts. There is no enforcement of visibility, account status, or follow relationships when choosing authors or generating content.

### Reactions: `post_likes()`

The function accepts a required `likes_count` argument and creates a **count-limited set of unique user–post reactions**. With existing users/posts and a non-negative target, a successful call on a fresh `likes` table inserts:

```text
reaction_count = min(likes_count, number_of_posts × number_of_users)
```

It loads all IDs from `posts` and `users`, randomly selects pairs, tracks already selected pairs in an in-memory set, and retries duplicates until it reaches the capped target. Unlike follow generation, duplicate samples do not consume a fixed attempt budget. Each pair independently receives either `'Like'` or `'Dislike'` and a time-zone-aware `Asia/Kolkata` timestamp. It commits once after the insertion loop and reports the **actual inserted reaction count**.

For the example configuration, this is `min(1000000, 5000 × 20000) = 1,000,000` reaction rows, or 1% of the possible pairs. A target of `100000000` or more produces all 100,000,000 possible pairs with those user/post counts. The target includes both reaction statuses and is not a per-post or per-user quota. Comments are generated separately in the next stage.

When the target is below the possible pair count, not every user reacts to every post; some users or posts may have no reactions. Authors may react to their own posts, regardless of post visibility, account status, or follow relationships. These are synthetic relationships, not a simulation of access-control rules. The function returns an error if no posts exist, then checks that users exist, **even when `likes_count=0`**. Zero or negative targets insert no reactions when both prerequisites are met; a target above the pair count is capped rather than rejected.

**Rerun behavior:** the function does not load existing reaction pairs before starting. Calling it on a populated `likes` table can fail on the unique user–post constraint; it does not update reactions or generate only missing pairs. Use it once after generating all desired users and posts in a fresh database. The success message's `Post Like(s)` count includes both positive and negative reactions.

### Comments: `comments_generator()`

- Loads all IDs from `posts` and `users`, returning an error if either table has no records.
- Runs `comment_count` insert iterations, selecting a random post and a random user independently with `secrets.choice()` each time.
- Generates comment text with `Faker.text(max_nb_chars=300)`.
- Supplies a time-zone-aware `Asia/Kolkata` ISO 8601 timestamp as `row_created_at`.
- Commits once after the insertion loop and reports the requested comment count.

For non-negative counts and valid prerequisites, a successful call inserts exactly `comment_count` rows. Unlike reactions, comment pairs are sampled **with replacement**, so repeated user–post pairs are allowed and there is no cap at the number of possible pairs. Some posts or users may receive no comments; others may receive multiple comments.

The generator does not enforce post visibility, account status, follow relationships, or whether the commenter is also the author. It selects users from `users`, while the declared foreign key references `profiles.user_id`; generate matching profiles first when calling it directly. There is no reply/thread model in the schema.

**Prerequisites and reruns:** posts and users must exist even when `comment_count=0`. A successful repeated call appends comments to the existing table rather than replacing them or checking for duplicates.

## Response contract and error handling

The schema initializer and all generator functions return the same four string-valued fields. The standalone `createdummyrecords.py` script prints these results; it does not itself return a result dictionary or expose a pipeline function. The API helpers use the same metadata fields: `get_home_route_function()` additionally returns a `system_info` dictionary on success, `get_database_route_function()` returns a `dict[str, int]` of table counts in `message`, the user/post helpers return a `list[dict[str, str]]` of details in `message`, and `get_profile_route_function()` returns a `dict[str, str]` in `message` for both matched and unmatched lookups. An unmatched profile uses `'default@default.com'` and `'Unknown'` rather than `None`. `write_server_log()` returns this four-field error shape on failure but `None`, not a success dictionary, on success:

| Field | Meaning |
| --- | --- |
| `status` | `"SUCCESS"` or `"ERROR"` |
| `file_name` | Logical component identifier, such as `"DB-Table-Create"` |
| `step` | Numbered processing stage, represented as a string |
| `message` | Success description or error message; a table-count dictionary, user/post-detail list, or single profile dictionary on successful database-backed helper calls |

These are **internal function results**, not HTTP response bodies. `app.py` maps successful home results to `{"message": "...", "system_info": {...}}`, successful database results to `{"records": {...}}`, successful user/post-detail results to `{"records": [...]}`, successful profile results directly to the 9-field object (without a wrapper), and API helper failures or other caught route exceptions to `{"message": "..."}` with HTTP `500`. Invalid `records` query values on either list endpoint and missing/empty profile `userid` return the same message-only shape with HTTP `400`. The user route does not parse `fields`; invalid `requested_fields` lists only produce field-validation errors in direct helper calls. An unmatched profile ID returns the placeholder object with HTTP `200`. Returned logging errors are ignored by `app.py` and do not alter these responses. See [HTTP endpoints](#http-endpoints) for the public response shapes.

The standalone script's final output line is `SUCCESS - Dummy Records Created Successfully`, not a JSON response. It is printed even after earlier errors, so it is not a reliable completion signal.

Example schema-creation response:

```json
{
  "status": "SUCCESS",
  "file_name": "DB-Table-Create",
  "step": "10",
  "message": "Table Created Successfully"
}
```

Example comment-generation failure when no posts exist:

```json
{
  "status": "ERROR",
  "file_name": "Comments-Generator",
  "step": "4",
  "message": "No Posts Found In \"posts\" Table"
}
```

Important behavior:

- Functions catch exceptions at numbered stages and usually return error dictionaries rather than propagating those exceptions.
- These are ordinary Python dictionaries, not JSON strings or HTTP responses. The JSON blocks above only illustrate their contents.
- `createdummyrecords.py` prints returned generator errors as `ERROR - [<file_name>:<step>] - <message>` and caught script exceptions as `ERROR - [Create-Dummy-Records:S<n>] - <message>`. It then attempts later stages rather than aborting, has no explicit failure exit, and prints the final success line unconditionally. Inspect the complete output and database contents instead of relying on the final line or exit status. The separate-dataset example stops on the first failed function result.
- `app.py` does not call the generator. Its setup/server-start exceptions print their `App:S<n>` diagnostic and exit with status `1`; database-query failures occur when requests reach the routes, which return HTTP `500`. Starting the server does not validate tables, counts, or integrity.
- Invalid integer configuration prints a script error at `S4`, but does not prevent either database reset or later generation attempts. Errors during or after deletion can remove existing data or logs and leave missing, empty, or partially populated replacement databases; the reset is not atomic across the two files.
- Both file deletions share the generator's `S5` `try` block. If deleting the social-media database fails, log-file deletion is skipped; if log-file deletion fails, the dataset may already have been removed. The script prints the error and continues against whichever files remain, so a failed reset can also leave old schemas or records in place.
- Schema creation uses separate connections and commits for the log table and each social-media table, so it is not one atomic transaction across either database. A later failure can leave partially initialized databases.
- Accounts are committed before profile generation, and there is no pipeline-wide rollback. A failure in a later stage does not undo previously committed stages.
- Stage numbers are diagnostic labels, not a stable interface. In particular, the comment insertion block is labeled `S6` in the source but currently returns `step: "5"` on an insertion exception; read the component and message together when diagnosing errors.

The current `get_users_route_function()` stages are `"1"` for imports, `"2"` for the database path, `"3"` for requested-field validation, `"4"` for the database query, `"5"` for full detail construction and field selection, and `"6"` for success. Field-validation errors use `file_name: "Get-Users-Route-Function"` and a string `message`; successful calls use the same metadata fields and a list-valued `message`.

The current `get_post_route_function()` stages are `"1"` for imports, `"2"` for the database path, `"3"` for the joined post/profile query, `"4"` for detail construction, and `"5"` for success. It uses `file_name: "Get-Post-Route-Function"` and returns a list-valued `message` on success. In `app.py`, the post handler is labeled `App:S8`.

The current `get_profile_route_function()` stages are `"1"` for imports, `"2"` for the database path, `"3"` for the joined account/profile query, `"4"` for building the profile or placeholder dictionary, and `"5"` for success. It uses `file_name: "Get-Profile-Route-Function"` and returns a dictionary-valued `message` on success. In `app.py`, the profile handler is labeled `App:S9`, and server startup is `App:S10`.

The standalone generator labels its final print block `S12`; this is not a returned function stage. Its schema/user/follow/post/reaction/comment calls are labeled `S6`–`S11`. In `db_table_create()`, log-table creation is stage `"3"`, the six social-media tables occupy stages `"4"`–`"9"`, and success is stage `"10"`. `get_home_route_function()` uses `"1"` for imports, `"2"` for system-information collection, and `"3"` for success. `write_server_log()` reports `"1"` for import errors, `"2"` for path/timestamp errors, and `"3"` for insertion errors, with `file_name: "Write-Server-Log"`.

## Inspecting and validating the database

### Read-only Python inspection

After running `createdummyrecords.py`, use this command to verify table counts and SQLite integrity without changing the database or accidentally creating a missing file. Run it before starting Flask; it can also inspect existing databases from another terminal while the application is running. A successful server startup or the generator's final success line does not replace these checks:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
database_uri = f"{database_path.as_uri()}?mode=ro"
tables = ("users", "profiles", "follows", "posts", "likes", "comments")

with closing(sqlite3.connect(database_uri, uri=True)) as connection:
    for table in tables:
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} row(s)")
    print("Integrity:", connection.execute("PRAGMA integrity_check").fetchone()[0])
    print("Foreign-key violations:", connection.execute("PRAGMA foreign_key_check").fetchall())
PY
```

With positive user/post counts and non-negative follow/reaction/comment counts, a successful fresh full-pipeline run should report `USERS_COUNT` rows in both `users` and `profiles`, a variable follow count no greater than `FOLLOWERS_COUNT`, `POSTS_COUNT` posts, `min(LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` reactions, `COMMENTS_COUNT` comments, `Integrity: ok`, and an empty foreign-key violation list. With `.env.example`, the counts are 5,000 users, 5,000 profiles, up to 4,000 follows, 20,000 posts, 1,000,000 reactions, and 100,000 comments. A database created only by `db_table_create()` has zero rows in all six tables.

These checks cover only the social-media database. To inspect `server_log` in the other database, use the [read-only log inspection example](#read-only-log-inspection). The schema initializer creates that table but does not insert request logs.

### Optional SQLite CLI inspection

If the SQLite command-line tool is installed:

```bash
sqlite3 -readonly database/DummySocialMedia.db
```

Inside the SQLite shell:

```sql
.tables
.schema profiles
PRAGMA table_xinfo(profiles);
PRAGMA integrity_check;
PRAGMA foreign_key_check;
```

`table_xinfo` includes the generated `user_name` and `user_birth_date` columns, unlike `table_info`; it also shows the ordinary `user_country_code` column and current defaults. The foreign-key check inspects stored relationships; it does not enable enforcement on application connections.

### Queries for the current schema

After a successful full-pipeline run with positive user/post counts, these queries return generated account/profile information, posts with authors and reaction counts, and follow counts. The comment query returns records when `COMMENTS_COUNT > 0`.

**Account and profile information:**

```sql
SELECT
    u.user_id,
    u.user_email,
    p.user_name,
    p.user_birth_date,
    p.user_city,
    p.user_country,
    p.user_country_code,
    u.user_account_status
FROM users AS u
JOIN profiles AS p ON p.user_id = u.user_id
ORDER BY u.id;
```

This query includes the stored generated birth date and country code. `/api/users` exposes the country code but no birth date; `/api/profile` reconstructs the date but omits the country code. `user_country_code` contains a three-letter ISO code when lookup succeeded or `'Unknown'` when it failed.

**Posts with authors and reaction counts:**

```sql
SELECT
    p.post_id,
    pr.user_name AS author_name,
    p.post_title,
    p.post_visibility,
    SUM(CASE WHEN l.like_status = 'Like' THEN 1 ELSE 0 END) AS like_count,
    SUM(CASE WHEN l.like_status = 'Dislike' THEN 1 ELSE 0 END) AS dislike_count
FROM posts AS p
JOIN profiles AS pr ON pr.user_id = p.user_id
LEFT JOIN likes AS l ON l.post_id = p.post_id
GROUP BY p.post_id, pr.user_name, p.post_title, p.post_visibility, p.row_created_at
ORDER BY p.row_created_at DESC
LIMIT 100;
```

**Follow counts per account:**

```sql
SELECT
    u.user_id,
    p.user_name,
    (SELECT COUNT(*) FROM follows AS f
     WHERE f.following_user_id = u.user_id) AS follower_count,
    (SELECT COUNT(*) FROM follows AS f
     WHERE f.follower_user_id = u.user_id) AS following_count
FROM users AS u
JOIN profiles AS p ON p.user_id = u.user_id
ORDER BY u.id;
```

**Comments with commenter and post information:**

```sql
SELECT
    c.id AS comment_id,
    c.post_id,
    p.post_title,
    pr.user_name AS commenter_name,
    c.comment_content,
    c.row_created_at
FROM comments AS c
JOIN posts AS p ON p.post_id = c.post_id
JOIN profiles AS pr ON pr.user_id = c.user_id
ORDER BY c.row_created_at DESC
LIMIT 100;
```

These are inspection queries, not authorization-aware feed or API implementations.

**Export query results as JSON yourself:**

`GET /api/users` exposes four fixed summary fields with a configurable `records` limit. `GET /api/profile?userid=<user-id>` exposes nine profile fields for one selected user as a top-level object. `GET /api/posts` exposes author names, titles, and bodies with a configurable `records` limit, while `GET /database` exposes table counts. No HTTP endpoint supports field selection. For additional fields, sorting, pagination, other tables, or file exports, query SQLite and serialize the results with Python's standard library. This read-only example prints up to 10 accounts and their profile names, including `user_id` (which both user/profile endpoints omit), without exposing password hashes:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
import json
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
database_uri = f"{database_path.as_uri()}?mode=ro"

with closing(sqlite3.connect(database_uri, uri=True)) as connection:
    connection.row_factory = sqlite3.Row
    rows = connection.execute("""
        SELECT u.user_id, u.user_email, p.user_name
        FROM users AS u
        JOIN profiles AS p ON p.user_id = u.user_id
        ORDER BY u.id
        LIMIT 10
    """).fetchall()

print(json.dumps([dict(row) for row in rows], indent=2))
PY
```

## Troubleshooting

| Symptom | Explanation and next step |
| --- | --- |
| Running a `createrecords/` support script, an API helper, or `log/writeserverlog.py` produces no output | These files only define functions. Import and call the relevant function, or run `uv run --locked createdummyrecords.py` for the full generation pipeline. |
| `createdummyrecords.py` finishes but no HTTP server is listening | Expected: generation and serving are separate. Inspect generation output and validate the databases, then start Flask with `uv run --locked app.py`. |
| `createdummyrecords.py` takes a long time | Argon2 hashing and large reaction targets can be expensive, especially near the full pair count. Use the smaller trial counts on the generator command; starting `app.py` alone does not run generation. |
| The generator prints errors followed by `SUCCESS - Dummy Records Created Successfully`, or exits normally despite errors | The script continues after errors and prints its final line unconditionally. Check every stage's output and validate table counts and integrity. The separate-dataset example stops on the first error. |
| Changing `.env` or setting count variables on `app.py` does not change the dataset | Expected: only `createdummyrecords.py` reads generation counts. Back up both databases, stop the server, and run the generator with the desired counts before restarting the API. |
| `GET /` returns host details rather than generated records | Expected: it returns a welcome `message` and `system_info` for the server machine. Use `GET /database` for table counts, `GET /api/users` for user details, `GET /api/posts` for post details, or the SQLite inspection/export examples for other records. |
| `GET /` returns HTTP `500` | Inspect the `Get-Home-Route-Function` component/step and response message. Ensure `psutil` is installed and the host permits memory and root-filesystem information collection. |
| `GET /database` returns numbers rather than record lists | Expected: its `records` field contains per-table integer row counts. Use `GET /api/users` for joined account/profile details or `GET /api/posts` for posts with author names, titles, and bodies. |
| `GET /database` returns HTTP `500` | Inspect the console's `Get-Database-Route-Function` component/step and the response's `message`. Verify the configured file exists and contains all six tables. A missing file can be created empty by SQLite before the query fails. |
| `GET /api/users` returns HTTP `400` | Supply an integer `records` query parameter or omit it for the default of `10`. Empty, decimal, and non-numeric values are rejected with `Invalid "records" Parameter; It Must Be An Integer.` |
| `GET /api/users` returns HTTP `500` | Inspect the console's `Get-Users-Route-Function` component/step and the response's `message`. Database errors occur at step `"4"`; verify `users`, `profiles`, and all four selected profile columns exist. The route ignores `fields` and does not reconstruct dates. A missing file can be created empty before a query fails, and integers outside SQLite's supported binding range can also fail. |
| `GET /api/users` returns only 10 records | Expected: the route defaults to `records=10`. Request a different positive limit, such as `/api/users?records=25`; the default limits the response, not the generated user count. |
| `GET /api/users` returns an empty list or fewer records than requested | `records=0` returns no rows. Otherwise, the limit is only an upper bound and the inner join only includes accounts with matching profiles. Check table counts and earlier generation errors; a schema-only database returns `{"records": []}`. |
| A negative `records` value returns every matching user or post | Expected SQLite behavior on both `/api/users` and `/api/posts`: a negative `LIMIT` is unlimited. Use a positive integer for a bounded response; the application does not enforce a positive range or maximum. |
| `/api/users` omits emails, usernames, birth dates, addresses, or `user_id` | Expected: it returns only `user_first_name`, `user_country_code`, `user_city`, and `user_bio`. Use `/api/profile?userid=<user-id>` for the nine-field profile or SQLite for identifiers and additional columns. |
| `user_country_code` appears in `/api/users` but not `/api/profile` | Expected: the user-summary helper includes it, while the nine-field profile helper omits it. The two endpoints have distinct response fields. |
| The stored `user_birth_date` differs from the profile API date's month abbreviation | SQLite uses fixed English abbreviations, while the profile helper reconstructs dates with locale-dependent Python `strftime('%d-%b-%Y')`. `/api/users` does not return a birth date. |
| `/api/users?fields=...` has no effect, even with unsupported names or `fields=,` | Expected: the HTTP route ignores `fields` and always returns all four summary fields. It does not reject unknown names or return empty objects for comma-only values. |
| A direct `get_users_route_function()` call returns `Invalid field(s)` | `requested_fields` can contain only `user_first_name`, `user_country_code`, `user_city`, and `user_bio`. Names are case-sensitive and are not trimmed or split. Unsupported names return an `ERROR` at step `"3"`; this is not HTTP query-parameter behavior. |
| A direct `get_users_route_function()` call reports a missing `records_limit` argument | Pass both `dummy_database_file_path` and an integer `records_limit`. Only the HTTP route supplies the default of `10`; the helper has no default. |
| `GET /api/posts` returns HTTP `400` | Supply an integer `records` query parameter or omit it for the default of `10`. Empty, decimal, and non-numeric values return the same invalid-records message as `/api/users`. |
| `GET /api/posts` returns HTTP `500` | Inspect the `Get-Post-Route-Function` component/step and response message. Query errors occur at step `"3"`; verify the database contains `posts` and `profiles`. A missing file can be created empty before the query fails, and integers outside SQLite's supported binding range can also fail. |
| `GET /api/posts` returns only 10 posts, fewer posts than requested, or an empty list | The default is `records=10`; the limit is an upper bound. `records=0` returns no rows, and the inner join omits posts without matching profiles. Empty required tables return `{"records": []}` rather than an error. |
| `/api/posts?fields=post_title` still returns all fields, or the response omits IDs, visibility, and reaction counts | Expected: the post endpoint has no field-selection support and always returns `author`, `post_title`, and `post_body`. Query SQLite directly for additional fields. |
| A direct `get_post_route_function()` call rejects `dummy_database_file_path` or reports a missing `records_limit` | Its signature is `get_post_route_function(database_file_path, records_limit)`. Pass the path using `database_file_path` and supply an integer limit; only the HTTP route supplies the default of `10`. |
| `GET /api/profile` returns HTTP `400` | Supply the exact query parameter `userid` with a nonempty value. `user_id` is the Python helper argument, not the HTTP parameter name. Missing or empty values return `Missing userid Parameter; Provide A Valid User Identifier.` |
| `GET /api/profile` returns HTTP `200` with `default@default.com` and `Unknown` values | No joined account/profile row matches the supplied ID. Use a current `users.user_id`, not a username or email; IDs change after regeneration. An account without a matching profile also produces this response. Unmatched IDs do not return HTTP `404` or `null` values. |
| `GET /api/profile` returns HTTP `500` | Inspect the `Get-Profile-Route-Function` component/step and response message. Query errors occur at step `"3"`; verify `users` and `profiles` exist. Invalid calendar dates fail at step `"4"`. A missing file can be created empty before the query fails. |
| `/api/profile` has no `records` wrapper or ignores `fields`/`records` | Expected: it returns one top-level object with all 9 profile fields. Only `userid` affects the lookup; there is no list limit or field-selection support. |
| A direct `get_profile_route_function()` call rejects `dummy_database_file_path` or `userid` | Its signature is `get_profile_route_function(database_file_path, user_id)`. Both arguments are required; the HTTP spelling `userid` is not a Python keyword argument. Direct calls return the profile dictionary in `message` and do not log requests. |
| Flask starts despite missing tables or earlier generation errors | `app.py` does not run generation or validate the databases at startup. `/` can work while data routes return HTTP `500` and logging silently fails. Generate and validate the databases separately before serving them. |
| `flask --app app run` cannot find an application | The Flask object is created inside `app.py`'s main block, not at import time. Use `uv run --locked app.py`; no importable WSGI application is currently provided. |
| Server startup reports that port 5000 is in use | Stop the conflicting service, or change the explicit port in `app.py` if needed. The project provides no command-line or environment setting for the server port. |
| `ModuleNotFoundError: No module named 'createrecords'` | Run from the repository root so the namespace package can be imported. The script uses the current working directory for import setup and the database location. |
| `--help` or `--dry-run` unexpectedly runs generation or starts Flask | Neither script interprets those flags. On `createdummyrecords.py` they still allow destructive generation; on `app.py` they still start the server. Use the separate-dataset example for a non-destructive trial. |
| `from createdummyrecords import create_dummy_records` raises `ImportError` | The current file is a main-block script, not a module exposing that function. Execute `uv run --locked createdummyrecords.py`, or call the six support functions as in the separate-dataset example. |
| `db_table_create()` reports a missing `log_database_file_path` argument | The initializer now requires both `dummy_database_file_path` and `log_database_file_path`. Create both parent directories before calling it. |
| `server_log` has no new rows despite HTTP responses | The route ignores returned logging errors. Check that the configured log file contains `server_log` and is writable. Only explicitly handled GET responses are logged successfully; automatic `HEAD` logging violates the method check, while Flask-generated `404`, `405`, and `OPTIONS` responses bypass the handlers. |
| `write_server_log()` returns `None` | Expected on success. Check for a non-`None` error dictionary rather than reading a success `status` field. |
| Direct logging returns `no such table: server_log` | Initialize the log database with `db_table_create(dummy_database_file_path=..., log_database_file_path=...)` first. The logger does not create tables, and a missing file can be created empty before the insert fails. |
| Old request logs disappear | Running `createdummyrecords.py` resets `log/ServerLog.db` along with the dataset. Restarting only `app.py` preserves them; check whether generation was run again or a different working directory selected another file. |
| `comments` is empty | Starting `app.py` does not insert comments. After generation, check `COMMENTS_COUNT` and every stage's console output; with a positive count, a successful full run generates comments. |
| `posts` is empty | Starting `app.py` does not insert posts. After generation, inspect console errors, `USERS_COUNT`, and `POSTS_COUNT`. The generator continues after earlier errors, so its final success line is not proof that posts were inserted. |
| `likes` is empty or contains fewer rows than requested | Zero or negative `LIKES_COUNT` inserts no reactions; positive targets are capped at `USERS_COUNT × POSTS_COUNT`. A successful fresh run with positive user/post counts inserts exactly the capped target. Otherwise, inspect earlier generation errors. |
| Users no longer react to every post | Expected when `LIKES_COUNT` is below the possible pair count. It defaults to `1000000`; set it to at least `USERS_COUNT × POSTS_COUNT` for a complete reaction matrix. |
| `users` or `profiles` are empty after a run | Check the console for errors and verify `USERS_COUNT`. Zero or negative user counts create no new accounts. A schema-only `db_table_create()` call never inserts data. |
| Fewer follows than `FOLLOWERS_COUNT` | The count is an attempt budget. Duplicate pairs are skipped without retries; self-follows are excluded. |
| Follow generation reports `Cannot choose from an empty sequence` | There are no accounts to sample. Generate users first; `FOLLOWERS_COUNT=0` skips follow attempts but does not bypass the full pipeline's user/post prerequisites. For a schema-only database, call `db_table_create()` directly. |
| Post generation reports `No Users Found In "users" Table` | Generate accounts and matching profiles first, or use a positive `USERS_COUNT` for the full pipeline. The post generator checks for users even when `POSTS_COUNT=0`. |
| Reaction generation reports `No Posts Found In "posts" Table` | Generate posts first. For the full pipeline, use a positive `POSTS_COUNT`; zero or negative values generate no posts and the reaction stage returns an error. |
| Reaction generation reports `No Users Found In "users" Table` | The reaction generator requires both posts and users. For direct calls, initialize the schema and generate accounts/profiles and posts before reactions. |
| A direct `post_likes()` call reports a missing `likes_count` argument | Pass both `dummy_database_file_path` and an integer `likes_count`, for example `post_likes(dummy_database_file_path="database/sample_social_media.db", likes_count=10)`. The helper does not read `.env` or supply a default; the standalone generator supplies `LIKES_COUNT`. |
| Comment generation reports `No Posts Found In "posts" Table` or `No Users Found In "users" Table` | Generate accounts, matching profiles, and posts first. Both tables must contain records even when `COMMENTS_COUNT=0`. |
| Some posts have no comments, or a user comments on the same post repeatedly | Expected: comment pairs are sampled independently with replacement. `COMMENTS_COUNT` is a total row count, not a per-post or per-user quota. |
| Direct generator reruns fail with a unique-constraint error | User generation retries profiles for all existing accounts; follow and reaction generation do not check existing database pairs. These functions are not idempotent. Use a separate fresh database for experiments rather than rerunning against data you need to keep. |
| A write reports `database is locked` after a failed generator call | Error paths do not consistently close SQLite connections or roll back transactions. A failed insert can retain a write lock until the connection is cleaned up. For experiments, use a fresh process and an isolated database; starting `app.py` does not repair a failed generation run. |
| Previous database records or request logs disappear | `createdummyrecords.py` intentionally unlinks both fixed database files before initialization. Restore backups if available and preserve both files before future generation runs. `app.py` does not delete them. |
| `cannot INSERT into generated column "user_name"` or `"user_birth_date"` | Manual or older code is supplying a generated column. Omit both from inserted values and update their source name/date columns instead; the current user generator already does this. |
| An existing `profiles` table lacks `user_birth_date` or `user_country_code`, or profile insertion reports a missing `user_country_code` column | `CREATE TABLE IF NOT EXISTS` does not migrate older tables. Use fresh database paths for a new dataset, or back up and migrate existing data separately. The current user generator commits accounts before profile insertion, so a failure can leave unprofiled accounts. |
| Generated `user_country` and `user_country_code` are both `'Unknown'` | Country generation or `pycountry.countries.lookup()` failed. This per-profile exception is caught and replaced with placeholders; it does not by itself make generation return `ERROR`. |
| `NOT NULL constraint failed: ...row_created_at` or `...row_inserted_at` | The six social-media tables require `row_created_at`; `server_log` requires `row_inserted_at`. Neither timestamp has a default. |
| Identifier length check fails | Current user/post IDs and relationship IDs must be exactly 16 characters, not eight. |
| `no such table: users`, `posts`, or another application table during a direct generator call | Initialize the same database path with `db_table_create()` first. A SQLite connection may create an empty database file if the path does not already exist. |
| `no such column: user_age` in a custom query | The schema stores birth-day, birth-month, and birth-year fields instead of a stored age. Update the query to use the current profile columns. |
| A manually inserted reaction fails its status check | Use exactly `Like` or `Dislike`, matching the case-sensitive schema values. |
| `unable to open database file` | Check both database paths and directory permissions. Run `mkdir -p database log` before generation; neither executable script nor the initializer creates parent directories. A `DB-Table-Create` error at step `"3"` concerns the log database. Read-only inspection additionally requires an existing file. |
| Configuration parsing reports an invalid integer | The generator prints `ERROR - [Create-Dummy-Records:S4]`, but continues to reset both files and attempt later stages. Use integer values, inspect partial results, and retry only after backing up data and logs you need. Do not rely on invalid configuration to prevent deletion. |
| `ModuleNotFoundError` for Flask, Faker, dotenv, Argon2, psutil, or pycountry | Run `uv sync --locked`, then execute through `uv run` from the repository root. A missing `pycountry` import is a `Users-Generator` error at step `"1"`, not a per-profile `'Unknown'` fallback. |
| Python version cannot satisfy the project | Install the selected interpreter with `uv python install 3.15`; the project declares Python `>=3.15`. |
| Generated-column schema creation fails on an old SQLite build | Inspect `sqlite3.sqlite_version` and use SQLite 3.31.0 or newer. |
| `ZoneInfoNotFoundError` for `Asia/Kolkata` | Install IANA time-zone data for the system or supply the Python `tzdata` package. It is not an unconditional project dependency; the lockfile includes it through Faker only on Windows. |

## Security, performance, and operational considerations

### Security and data handling

- **Development data only:** fictional records and demo password hashes are not a production account system. The account generator's password input is the user ID, not an independently chosen secret.
- **No authentication or authorization:** none of the five Flask endpoints has a login flow, permission layer, or visibility enforcement. `/database` exposes table counts; `/api/users` exposes first names, country codes, cities, and bios; `/api/profile` exposes names, email, username, formatted birth date, address, city, country, and bio for any matching supplied user ID; and `/api/posts` exposes author names, titles, and bodies regardless of visibility. No endpoint returns password hashes; restrict access if you point the helpers at non-synthetic data. Fixed summary fields, a response limit, or possession of a user ID are not access-control policies.
- **Host information is public to callers:** `/` exposes the server's CPU count, total memory, root-filesystem capacity, and OS platform string without authentication.
- **Request logs contain client metadata:** `ServerLog.db` stores client IP addresses and encoded query parameters without encryption, redaction, or per-row expiration. Logs accumulate across server restarts without a retention limit; a successful generator reset removes the entire file. Keep secrets out of URLs, back up logs before regeneration if needed, and apply your own access and retention policy.
- **Development server only:** `app.py` enables Flask debug mode and binds to `0.0.0.0:5000`. Do not expose its debugger or development server to untrusted networks or use this configuration in production.
- **Local storage:** SQLite files and backups are not encrypted by this application. Git ignore rules prevent routine tracking, not local access or accidental disclosure.
- **Declared versus enforced relationships:** enable `PRAGMA foreign_keys = ON` on every relevant connection in any future integration that needs referential integrity. Setting it once in a separate SQLite shell does not change the application's connections.
- **Parameterized record values:** generator inserts use bound parameters for values. Generated text is not HTML sanitization; downstream interfaces must still handle content appropriately.

### Performance and reproducibility

- **Reaction volume is configurable:** for `U` users, `P` posts, and non-negative `L = LIKES_COUNT`, the active reaction generator inserts `min(L, U × P)` rows on a fresh database. The default 5,000 users and 20,000 posts allow 100,000,000 unique pairs, but the default target inserts only 1,000,000 reactions. Requesting the full matrix still scales multiplicatively.
- **Random pair rejection adds overhead:** reaction generation keeps an in-memory set proportional to the inserted target and retries duplicate samples. The closer the target is to all `N = U × P` possible pairs, the harder it is to sample unseen pairs. Collecting the full matrix takes approximately `N log N` draws in expectation; use a smaller `LIKES_COUNT` to limit density and cost.
- **Argon2 is intentionally resource-intensive:** each generated account hash uses roughly 64 MiB of configured Argon2 working memory, along with the configured time cost and parallelism.
- **Follow attempts are not an exact target:** duplicates consume the attempt budget, and rebuilding the non-self candidate list on each attempt adds work proportional to the user count. Large budgets do not guarantee a complete follow graph.
- **Comments scale with the requested count:** comment generation performs one insert per requested row. It does not deduplicate user–post pairs or guarantee an even distribution across posts.
- **Table counts are queried on demand:** `/database` runs six `SELECT COUNT(*)` queries per request, without caching. It does not load full records into the response, but counting large tables still adds database work.
- **System information is collected on demand:** `/` calls `psutil` for CPU, RAM, and root-filesystem totals on each request rather than serving a cached snapshot.
- **Request logging adds synchronous writes:** explicitly handled responses wait for a separate SQLite insert/commit attempt before returning. Log growth is unbounded across server restarts; the file is removed by a successful generator reset. Returned logging errors are ignored by the application; this is not a durable audit trail.
- **User details have a configurable but uncapped limit:** `/api/users` applies SQL `LIMIT ?` and defaults to 10 rows, then builds the selected response list on each request. There is no maximum limit, offset/page/cursor pagination, or caching. Negative limits fetch all matching rows, and large positive limits can still increase memory usage and response size substantially.
- **HTTP user fields are fixed:** `/api/users?fields=...` is ignored and does not reduce payload or query work. A direct helper call with `requested_fields` selects response keys only after fetching and constructing all four summary values; it does not reduce row count or provide database-level column projection.
- **Post details have a configurable but uncapped limit:** `/api/posts` defaults to 10 rows and builds a joined author/title/body list on each request. Negative limits fetch all matching posts, and large positive limits can produce substantial payloads because generated bodies contain several paragraphs. There is no field selection, pagination, explicit ordering, or caching.
- **Profile lookup queries on demand:** `/api/profile` runs a parameterized account/profile join and builds one 9-field object for each nonempty `userid` request. It does not cache profiles, select a field subset, or validate ID format; an unmatched ID still returns a successful placeholder response.
- **No reproducible seed interface:** `secrets`-based identifiers and selections, Faker content, and randomly salted hashes vary between runs. Seeding Faker alone would not make the full dataset deterministic.
- **No coordinated pipeline transaction:** each function manages its own database work, and accounts are committed before profiles. Error paths do not consistently guarantee connection cleanup or transaction rollback; a failed insert can retain a write lock and make subsequent writes report `database is locked`. The code does not provide a pipeline-wide rollback, migration system, or retry policy.
- **Generation reruns are destructive, not incremental:** each `createdummyrecords.py` execution attempts to replace both the dataset and the request-log database, even after a configuration error. Direct account/profile, follow, and reaction calls may leave partial results or fail on existing records; post and comment generation append new rows. Neither mode implements a resumable seeding workflow. Server restarts alone do not regenerate or reset data.

## Development notes

The repository currently contains no automated test suite or configured CI workflow. `createdummyrecords.py` is the standalone generation entry point, and `app.py` independently registers five routes backed by `apiendpoint/gethomeroute.py`, `apiendpoint/getdatabaseroute.py`, `apiendpoint/getusersroute.py`, `apiendpoint/getpostroute.py`, and `apiendpoint/getprofileroute.py`, with request logging through `log/writeserverlog.py`.

For a manual smoke test that preserves both existing application databases, use the [separate-dataset example](#alternative-generate-a-separate-dataset-programmatically), then run the read-only count, integrity, foreign-key, and query checks against its sample path. You can also call `get_database_route_function(dummy_database_file_path=...)` and `get_users_route_function(dummy_database_file_path=..., records_limit=10)` with that sample path to check the API helpers without starting the application. The former returns counts; the latter returns a limited summary list with all four string-valued fields by default. Add `requested_fields=["user_first_name", "user_country_code"]` to check a subset, `requested_fields=[]` for empty objects, or `requested_fields=["user_id"]` for a field-validation error at step `"3"`. Over HTTP, check that `/api/users?fields=user_first_name` still returns all four fields.

Use `PRAGMA table_xinfo(profiles)` and the [account/profile query](#queries-for-the-current-schema) to inspect both stored generated columns, the `'Unknown'` text defaults, and generated country codes. Check that valid country lookups have alpha-3 codes and that failed lookups store `'Unknown'` in both country fields. `requested_fields=["user_country_code"]` should succeed and return only that field in a direct user-helper call; adding other database columns does not automatically expand the API field set. Schema defaults apply when a column is omitted, not when an explicit empty string or SQL `NULL` is supplied; generator/API fallbacks are separate behavior.

Call `get_post_route_function(database_file_path="database/sample_social_media.db", records_limit=10)` to check posts without starting the application. The sample has 3 posts, so a successful call returns 3 dictionaries containing `author`, `post_title`, and `post_body`. Try `records_limit=0` for an empty list or `records_limit=-1` for all matching posts; this helper has no field-selection argument.

Call `get_profile_route_function(database_file_path="database/sample_social_media.db", user_id=...)` with a user ID obtained from the sample database to check a single profile. The helper returns a 9-field dictionary in `message`, not a list. Try a known-unmatched ID or an empty string to check the default email and eight `Unknown` placeholders; the HTTP route alone rejects missing/empty `userid`. For HTTP checks after application startup, verify matching and unmatched lookup responses, missing/empty `userid` returning `400`, ignored `fields`/`records`, and a corresponding request-log row for each handled GET. Use current IDs from the application database rather than IDs from the separate sample.

Call `get_home_route_function()` directly to verify the welcome message and `system_info` without generating data. To test logging, use the [direct logging example](#read-only-log-inspection) with `log/sample_server_log.db`, check that it returns `None`, and inspect that sample file with the read-only log query. Direct API helper calls do not log requests; logging is performed by `app.py`'s route handlers.

Known implementation limitations include:

- No application-level foreign-key enabling, generation-count range validation, positive/maximum API record-limit validation, reset confirmation, pipeline-wide transaction, or resumable generation.
- Follow counts are attempt-based rather than guaranteed totals. Reactions have a configurable total target, capped at the possible user–post pairs, but no per-user/per-post quotas or visibility-aware sampling.
- No threaded comments, visibility-aware sampling, general-purpose export helper, or follow/reaction/comment HTTP endpoints. `/api/users` provides a configurable result limit and four fixed summary fields; `/api/posts` provides a configurable limit and three fixed post-detail fields. Neither list endpoint provides HTTP field selection, row filtering, pagination, explicit ordering, or ID lookup; `/api/profile` provides single-user-ID lookup with all 9 profile fields, and `/database` provides counts only. The user helper supports direct-call selection from its four fields and rejects unknown names before querying. Profile lookup validates only nonemptiness, ignores `fields`/`records`, and returns a placeholder HTTP `200` object for unmatched IDs instead of `404`.
- No importable full-pipeline function, Flask application factory/WSGI object, or production-server configuration. The generator continues after errors and prints a final success line unconditionally; the server performs no startup database validation. Neither script provides a pipeline rollback or restores deleted databases.
- No automatic database-directory creation. Both file paths are required by the schema initializer, and the standalone generator attempts both resets before log-schema creation, so a log setup failure does not preserve the old dataset or logs.
- No request-log rotation, redaction, complete access logging, or handling of returned logging errors in the routes. Host system information is exposed without authentication.

The examples in this README do not change those behaviors; they show how to use and inspect the existing implementation.

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the complete terms.

The MIT License permits use, copying, modification, merging, publication, distribution, sublicensing, and sale of the software, provided that the copyright and permission notices are retained in copies or substantial portions of the software.

The software is provided **"AS IS"**, without warranty of any kind. Refer to the license file for the full warranty disclaimer and limitation of liability.

# Social Media Data Generation

**A Python, SQLite, and Flask toolkit for generating synthetic social-media datasets and exploring relational data models.**

The project combines a relational social-media schema with generators for fictional accounts, profiles, follow relationships, posts, reactions, and comments. Profiles include SQLite-generated usernames and formatted birth dates, country names and ISO 3166-1 alpha-3 country codes, and subdivision names/codes stored as `user_city` and `user_city_code`. These subdivisions are sampled independently of the country and are not necessarily cities. Accounts store verification as `'true'`/`'false'` text and can have `'active'`, `'suspended'`, or `'deleted'` status. The standalone `createdummyrecords.py` script initializes and populates the databases. A separate Flask application, `app.py`, serves a JSON welcome response with host system information, per-table row counts, 16-field account/profile details, posts with author names, and a six-field user activity summary containing names, authored posts, reaction/comment counts, and followed-user names. User and post lists have configurable record limits, but their HTTP response fields are fixed; `user_city_code` is stored only in SQLite, not exposed by the API. Handled requests are logged to a separate SQLite database, including request/response headers and response-body size in bytes. It is intended as a development and experimentation tool for working with social-media-shaped data without relying on a live platform or real user records.

**Project version:** `0.1.0` · **Python requirement:** `>=3.15` · **Storage:** SQLite · **Dependency management:** uv · **License:** [MIT](LICENSE)

> [!IMPORTANT]
> **From the repository root, install dependencies, configure `.env`, create the required directories with `mkdir -p database log`, run `uv run --locked createdummyrecords.py`, and then start the API with `uv run --locked app.py`.** Generation and serving are separate operations: `app.py` does not initialize tables, generate records, or reset either database. `GET /` returns a welcome message and system information, `GET /database` returns row counts for the six social-media tables, `GET /api/users` returns up to 10 records with all 16 account/profile fields (including `user_id`), and `GET /api/posts` returns up to 10 posts with `author`, `post_title`, and `post_body`. Both list endpoints accept `?records=25` and ignore `fields`. `GET /api/profile?userid=<user-id>` returns a top-level six-field activity summary: `user_first_name`, `user_last_name`, `posts`, `total_likes`, `total_comments`, and `following`. Missing or empty `userid` returns HTTP `400`; an unmatched nonempty ID returns HTTP `200`, normally with `Unknown` names, empty lists, and zero counts. Inspect all generation output and validate the databases before serving them: the generator currently continues after errors and prints its final success line unconditionally.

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
4. **Request logging:** record handled requests, request/response headers, response status codes, and response-body byte counts in `log/ServerLog.db`.

### Current implementation status

| Component | Status |
| --- | --- |
| `createdummyrecords.py` | Standalone executable script; loads `.env`, resets both fixed database paths, initializes both schemas, and attempts the complete generation pipeline; no callable `create_dummy_records()` function |
| `createrecords/*.py` | Six reusable modules for schema creation and record generation |
| `app.py` | Executable Flask application against existing databases; registers `GET /`, `GET /database`, `GET /api/users`, `GET /api/posts`, and `GET /api/profile` without running generation |
| `apiendpoint/getroute/homeroute.py` | Defines `home_route_function()` to supply the welcome result and host CPU, memory, storage, and OS information |
| `apiendpoint/getroute/databaseroute.py` | Defines `database_route_function(dummy_database_file_path)` to query row counts for all six tables |
| `apiendpoint/getroute/usersroute.py` | Defines `users_route_function(dummy_database_file_path, records_limit, requested_fields=None)` to return 16 string-valued account/profile fields by default and validate optional field selection for direct Python calls; the HTTP route uses the default full field list |
| `apiendpoint/getroute/postroute.py` | Defines `post_route_function(database_file_path, records_limit)` to return limited posts joined with profile names, with `author`, `post_title`, and `post_body` fields and `Unknown` fallbacks |
| `apiendpoint/getroute/profileroute.py` | Defines `profile_route_function(database_file_path, user_id)` to return names, all authored posts, counts of reactions/comments made by that user, and followed-user display names; unmatched profiles use `Unknown` names and no posts |
| `log/writeserverlog.py` | Defines `write_server_log(...)` to append request metadata, JSON-serialized request/response headers, and response-body byte counts to the separate `server_log` table |
| JSON output | Welcome/system information from `GET /`, table counts from `GET /database`, user details from `GET /api/users`, post details from `GET /api/posts`, and user activity from `GET /api/profile`; full follow/reaction/comment records, request logs, and custom exports require manual SQLite queries |

`createdummyrecords.py` attempts all six stages in the following order. A returned `ERROR` or caught exception is printed, but does not stop later stages:

| Stage | Function | Behavior |
| --- | --- | --- |
| 1. Initialize schemas | `db_table_create()` | Creates `server_log` in the log database, then `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` in the social-media database |
| 2. Generate accounts and profiles | `users_generator()` | Inserts credentials into `users` and identity, birth-date components, address, country name/code, subdivision name/code, and bio data into `profiles`; SQLite derives `user_name` and `user_birth_date` |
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
    G --> H[Generate profiles with country and subdivision codes for all account IDs]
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

The welcome helper reads host system information without querying the social-media database. `/database` queries the current table counts on each request. `/api/users` queries 16 account/profile columns, including user IDs, account state, and stored generated birth dates, while `/api/posts` queries posts joined with author profile names. These two list endpoints use a request-specific record limit (default `10`) and ignore `fields`. The user helper supports field selection when called directly from Python. `/api/profile` uses the required `userid` parameter to query names and authored posts, counts of reactions/comments made by the user, and names of users they follow. All five route handlers also attempt to write a request log. None of the data-query helpers checks integrity, enforces relationships, or verifies that counts match the generation configuration.

Each post stores its author directly in `posts.user_id`; there is no separate author-mapping stage.

### Repository layout

```text
Social-Media-Data-Generation/
├── app.py                          # Serve existing data through five Flask routes
├── apiendpoint/
│   └── getroute/
│       ├── homeroute.py             # Welcome and host system-information helper for GET /
│       ├── databaseroute.py         # Six-table row-count helper for GET /database
│       ├── usersroute.py            # 16-field account/profile details; direct-call field selection
│       ├── postroute.py             # Limited post titles/bodies with title-cased author names
│       └── profileroute.py          # User names, authored posts, activity counts, and following
├── createdummyrecords.py           # Standalone destructive reset and generation script
├── createrecords/
│   ├── dbtablecreate.py             # Six social-media tables and a separate server_log table
│   ├── usersgenerator.py            # Accounts/profiles with country and subdivision names/codes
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

`apiendpoint/`, `apiendpoint/getroute/`, `createrecords/`, and `log/` have no `__init__.py` files; Python imports them as namespace packages when the repository root is on `sys.path`. Run the documented commands from the repository root. Both executable scripts add the current working directory to `sys.path`. When using support functions with databases outside the repository, keep the repository root importable; database paths do not locate the project's source code for you.

**API helper organization:** all five GET helpers now live in `apiendpoint/getroute/`. Import them through `apiendpoint.getroute.<module>` and use the function names in the reference below, without the former `get_` prefix. The old flat helper modules and prefixed function names are not provided as compatibility aliases. Helper relocation and renaming affect Python imports and diagnostic component names; the five HTTP paths remain unchanged. Separately, `/api/profile` now returns the six-field activity summary documented below, replacing its former nine-field account/profile-detail response.

### Function reference

Schema and generation functions return `dict[str, str]` using the [shared response contract](#response-contract-and-error-handling). The API helpers use the same metadata fields, but `home_route_function()` adds `system_info`, `database_route_function()` returns a dictionary of table counts in `message`, the user/post helpers return lists of detail dictionaries in `message`, and `profile_route_function()` returns a single profile dictionary in `message`. The logging helper returns `None` on success or an error dictionary on failure.

| Module | Function signature | Responsibility |
| --- | --- | --- |
| `createrecords.dbtablecreate` | `db_table_create(dummy_database_file_path: str, log_database_file_path: str)` | Create the log table and six social-media tables without creating parent directories |
| `createrecords.usersgenerator` | `users_generator(dummy_database_file_path: str, user_count: int)` | Insert accounts, then profiles for all account IDs |
| `createrecords.followersgeneration` | `followers_generation(dummy_database_file_path: str, followers_count: int)` | Attempt random, non-self follow relationships |
| `createrecords.postsgenerator` | `posts_generator(dummy_database_file_path: str, post_count: int)` | Insert post records |
| `createrecords.postlikes` | `post_likes(dummy_database_file_path: str, likes_count: int)` | Insert the requested number of unique user–post reactions, capped at the possible pair count |
| `createrecords.commentsgenerator` | `comments_generator(dummy_database_file_path: str, comment_count: int)` | Insert comments for randomly selected posts and users |
| `apiendpoint.getroute.homeroute` | `home_route_function()` | Return the welcome message, host system information, and internal success metadata |
| `apiendpoint.getroute.databaseroute` | `database_route_function(dummy_database_file_path: str)` | Query current counts for `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` |
| `apiendpoint.getroute.usersroute` | `users_route_function(dummy_database_file_path: str, records_limit: int, requested_fields: list \| None = None)` | Validate optional field selection, join `users` and `profiles` on `user_id`, apply `LIMIT ?`, and return all or selected fields from the 16-field detail record with per-field fallbacks |
| `apiendpoint.getroute.postroute` | `post_route_function(database_file_path: str, records_limit: int)` | Join `posts` and `profiles` on `user_id`, apply `LIMIT ?`, and return string-valued author names, titles, and bodies |
| `apiendpoint.getroute.profileroute` | `profile_route_function(database_file_path: str, user_id: str)` | Query names and authored posts, count reactions/comments by `user_id`, and list followed-user names in a six-field activity dictionary |
| `log.writeserverlog` | `write_server_log(log_database_file_path: str, request_method: str, request_http_headers: str, request_path: str, request_parameter: str, response_status_code: int, response_http_headers: str, response_size_in_bytes: int, client_ip: str)` | Append a timestamped request log including serialized headers and body size; all nine arguments are required; return `None` on success or an error dictionary on failure |

For direct calls, initialize the schema and generate accounts/profiles before posts, then generate reactions and comments. Follow generation only depends on accounts. The generators do not initialize missing tables for you. See the [programmatic generation example](#alternative-generate-a-separate-dataset-programmatically) for a complete sequence that preserves the main database.

The six `createrecords/` modules, the five `apiendpoint/getroute/` helpers, and `log/writeserverlog.py` define callable functions; executing these support files directly only defines those functions. `createdummyrecords.py` and `app.py` both have `if __name__ == '__main__'` blocks: executing the former runs generation, and executing the latter starts Flask. Importing either script does not run its main block. There is no `create_dummy_records()` function to import; use the support functions for programmatic generation. The Flask object and routes are also defined inside `app.py`'s main block, so it is not currently exposed as an importable Flask CLI/WSGI application.

## Requirements and technology stack

### Runtime requirements

- **Python 3.15 or newer**, as declared in `pyproject.toml`. `.python-version` selects the `3.15` interpreter series.
- **uv** for the recommended dependency installation and execution workflow.
- A Python build with **SQLite support**. The schema uses stored generated columns, requiring SQLite **3.31.0 or newer**.
- Existing parent directories and write access for both database files, including permission to replace both the dataset and the request-log database.
- IANA time-zone data for `Asia/Kolkata` when generating records **or writing request logs**, including requests handled by `app.py`. Some systems need an additional system time-zone package or the Python `tzdata` package. The lockfile includes `tzdata` as a Windows-only transitive dependency of Faker, not as an unconditional project dependency. Without this data, the logger can return an error that the routes silently ignore even when HTTP responses succeed.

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
USERS_COUNT=1000
FOLLOWERS_COUNT=500
POSTS_COUNT=20000
LIKES_COUNT=100000
COMMENTS_COUNT=10000
```

These values match **both `.env.example` and all five script fallbacks**; the [configuration table](#configuration) lists them. Spaces around `=` in the example file are accepted by `python-dotenv`. `USERS_COUNT` controls account/profile generation; `FOLLOWERS_COUNT` controls follow-generation **attempts**, not a guaranteed number of rows. `POSTS_COUNT` and `COMMENTS_COUNT` control how many post and comment records are generated. `LIKES_COUNT` is the **total reaction target**, including both `Like` and `Dislike` rows, not a per-user or per-post count. The generator retries duplicate samples until it inserts `min(LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` unique pairs. The example values produce **100,000 reaction rows** out of 20,000,000 possible pairs and **10,000 comments** after a successful fresh run. Use positive user and post counts for the full pipeline; follow, reaction, and comment counts may be zero. `app.py` does not load `.env` or read these counts.

If you already have a `.env` from an older version, update its counts to the example values above or keep your own overrides. Existing values are not rewritten when the code defaults change. Add `LIKES_COUNT=100000` to match the current example; when omitted from both `.env` and the process environment, it falls back to `100000` rather than automatically requesting every possible reaction pair. Set `LIKES_COUNT` to at least `USERS_COUNT × POSTS_COUNT` only if you deliberately need the full matrix; the example user/post counts would produce 20,000,000 reaction rows.

> [!IMPORTANT]
> A missing `.env` does **not** select the small trial dataset below. With no process overrides, the fallbacks request 1,000 users, 500 follow attempts, 20,000 posts, 100,000 reactions, and 10,000 comments—the same counts as `.env.example`. Explicitly set all five smaller trial counts for a quick smoke test.

The example dataset includes 1,000 Argon2 password hashes, 20,000 multi-paragraph posts, 100,000 reaction inserts, and 10,000 comments, so generation can still take substantial time, memory, and disk space. For a faster first run, use the [smaller trial dataset](#optional-use-a-smaller-trial-dataset) below; its counts intentionally override the example configuration and fallback defaults. Flask starts only when you run the separate server command.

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
SUCCESS - Tables Created Successfully
SUCCESS - 1000 User(s) Records Generated And Inserted Successfully
SUCCESS - 1000 Profile(s) Records Generated And Inserted Successfully
SUCCESS - <actual-follow-count> Follower(s) Generated And Inserted Successfully
SUCCESS - 20000 Post(s) Generated And Inserted Successfully
SUCCESS - 100000 Post Like(s) Generated And Inserted Successfully
SUCCESS - 10000 Comment(s) Generated And Inserted Successfully
SUCCESS - Dummy Records Created Successfully
```

`<actual-follow-count>` is a placeholder for the number of inserted follow pairs. Duplicate samples are skipped, so this may be less than `FOLLOWERS_COUNT`. Existing environment variables or a different `.env` can also change the counts. The account success line is printed inside `users_generator()` immediately after committing accounts; the profile success line comes from its returned result and is printed by the main script. An account success line alone does not prove profile generation succeeded.

No Flask startup messages follow this command. If either database already existed, its removal is reported before schema creation and generation; when both existed, the messages are:

```text
SUCCESS - Existing Database File Removed: "DummySocialMedia.db"
SUCCESS - Existing Log Database File Removed: "ServerLog.db"
```

The resulting social-media database contains six application tables, and `log/ServerLog.db` contains the separate `server_log` table. With the example configuration, a successful fresh run inserts 1,000 accounts and 1,000 profiles, up to 500 follows, 20,000 posts, 100,000 reactions, and 10,000 comments. The message `Post Like(s)` counts both `Like` and `Dislike` rows. Each generator execution attempts to replace both database files; server restarts do not. A failed reset can leave either existing file in place. See [Inspecting and validating the database](#inspecting-and-validating-the-database) for read-only checks.

### 5. Start the API against the generated databases

```bash
uv run --locked app.py
```

Alternatively, run `uv run --locked python -m app` from the repository root. These server commands do not generate data, load the generation counts, reset files, or initialize tables. Restarting the server reuses the existing dataset and appends to the existing request log.

Visit `http://127.0.0.1:5000/` for the welcome message and host system information, `/database` for table counts, `/api/users` for up to 10 records with 16 account/profile fields, or `/api/posts` for up to 10 posts with author names, titles, and bodies. Append `?records=25` to either list endpoint to request more; neither supports HTTP field selection. Use `/api/profile?userid=<user-id>` for one user's names, authored posts, activity counts, and following; copy a `user_id` from `/api/users` or obtain one with the [read-only profile lookup query](#get-apiprofile--profile-lookup-by-user-id). Each handled GET attempts to append a row to `log/ServerLog.db`. Press **Ctrl+C** to stop the server.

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
> Existing tables are not upgraded just by calling `db_table_create()` again. An older `users` table may still constrain `user_is_verified` to integer values `0`/`1`, which are incompatible with the current generator's `'true'`/`'false'` values. An older `profiles` table will not gain `user_birth_date`, `user_country_code`, or `user_city_code`, nor will its existing defaults change. The current user generator inserts both code columns, so a profile-schema mismatch can fail after account rows have been committed. For experiments, choose fresh database paths. To preserve and upgrade existing data, back up both files and perform a separate migration, including conversion of old verification values. Running `createdummyrecords.py` recreates the schema by deleting the databases, not by migrating them; starting `app.py` does neither.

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

| Variable | Script fallback | `.env.example` value | Parsing | Current effect |
| --- | --- | --- | --- | --- |
| `USERS_COUNT` | `1000` | `1000` | `int(...)` | Number of new account records; profiles are then generated for all account IDs |
| `FOLLOWERS_COUNT` | `500` | `500` | `int(...)` | Number of random follow-generation attempts |
| `POSTS_COUNT` | `20000` | `20000` | `int(...)` | Number of post records to generate |
| `LIKES_COUNT` | `100000` | `100000` | `int(...)` | Total unique reaction target (`Like` and `Dislike` combined), capped at `USERS_COUNT × POSTS_COUNT` on a fresh run |
| `COMMENTS_COUNT` | `10000` | `10000` | `int(...)` | Number of comment records to generate |

All five counts are parsed sequentially in one `try` block before database initialization, in the order `USERS_COUNT`, `FOLLOWERS_COUNT`, `POSTS_COUNT`, `COMMENTS_COUNT`, then `LIKES_COUNT`. An invalid integer, including an invalid `LIKES_COUNT`, prints an `ERROR - [Create-Dummy-Records:S4]` diagnostic, but the script **continues to database deletion and later stages**. Counts assigned before the failure can still be used, while unassigned counts cause further errors; there is no safe validation-only path. Existing process environment variables take precedence over `.env` under the default `load_dotenv()` behavior. A missing `.env` is not itself an error; process values and script fallbacks still apply. `.env.example` is not loaded automatically: copying it to `.env` selects 1,000 users, 500 follow attempts, 20,000 posts, 100,000 reactions, and 10,000 comments unless process values override them. If neither source supplies a variable, its script fallback applies independently and matches the corresponding example value. Existing `.env` values remain overrides even if they came from an older, larger configuration. No positive-range validation is implemented. For a successful full pipeline, use `USERS_COUNT > 0`, `POSTS_COUNT > 0`, `FOLLOWERS_COUNT >= 0`, `LIKES_COUNT >= 0`, and `COMMENTS_COUNT >= 0`. Use at least two users for meaningful follows; one user produces no follows. Validate configuration and back up both databases before executing the generator.

Zero or negative user/post counts do not provide a supported schema-only mode for `createdummyrecords.py`: the post generator requires users even when asked to generate zero posts, and the reaction and comment generators require existing posts and users. With no users, positive follow attempts fail even earlier. `LIKES_COUNT=0` and `COMMENTS_COUNT=0` skip their respective inserts, but both generators still check their user/post prerequisites. Negative follow/reaction/comment counts are not rejected; they make no insert attempts. For schema-only initialization, call `db_table_create()` directly as shown above.

Other settings are currently defined in code:

| Setting | Current value or behavior |
| --- | --- |
| Database location | Both executable scripts use `<current-working-directory>/database/DummySocialMedia.db`; support functions accept an explicit path |
| Database reset policy | `createdummyrecords.py` attempts to delete both existing database files on every execution; `app.py` never resets them; parent directories must already exist |
| Request-log database location | Both scripts use `<current-working-directory>/log/ServerLog.db`; `db_table_create()` and `write_server_log()` accept an explicit log path |
| Request-log retention | Server restarts preserve existing logs; a successful generator reset deletes them; no rotation or retention limit |
| Request-log headers | `json.dumps(dict(request.headers))` and `json.dumps(dict(response[0].headers))`, stored as text without redaction |
| Request-log response size | `len(response[0].get_data())`, stored as an integer byte count for the serialized response body; excludes HTTP headers |
| Home system information | Logical CPU count, total RAM, total root-filesystem capacity, and OS platform string, collected for each `GET /` |
| Flask bind address and port | `0.0.0.0:5000` (all network interfaces); use `http://127.0.0.1:5000/` locally |
| Flask debug and reloader settings | `debug=True`, `use_reloader=False` |
| User-detail response limit | `/api/users` defaults to `10`; override with the `records` query parameter, which is parsed with `int()` |
| User-detail response fields | All 16 fields listed in the [user endpoint reference](#get-apiusers--user-details), including `user_id`, email, verification/account status, and profile details; all values are strings; `fields` is ignored over HTTP; direct Python helper calls can select a subset |
| Post-detail response limit | `/api/posts` defaults to `10`; override with the `records` query parameter, which is parsed with `int()` |
| Post-detail response fields | Always `author`, `post_title`, and `post_body`; no `fields` selection |
| Profile lookup parameter | `/api/profile` requires a nonempty `userid`; its value is passed unchanged to the parameterized user-ID query |
| Profile lookup response | One top-level six-field activity object with names, authored posts, counts of reactions/comments made by the user, and followed-user names; unmatched IDs normally return `Unknown` names, empty lists, and zero counts with HTTP `200` |
| Profile activity limits | No limit, pagination, or explicit ordering for `posts` or `following`; `records` and `fields` are ignored |
| Profile reaction-count meaning | `total_likes` counts all rows in `likes` with the requested `user_id`, including both `Like` and `Dislike`; it is not a count of reactions received by the user's posts |
| Post author response format | First and last names each use `(value or 'Unknown').title()` and are joined with a single space |
| Stored profile birth-date format | SQLite derives `profiles.user_birth_date` from the three birth-date components using `printf()` and fixed English month abbreviations, such as `15-Jun-1995` |
| API birth-date response format | `/api/users` selects the stored generated `user_birth_date` column with fixed English month abbreviations; `/api/profile` does not select, reconstruct, or return birth dates |
| Generated profile country code | `pycountry.countries.lookup(generated_country).alpha_3`, using a Faker country name; location generation retries up to 100 times before assigning all four location fields `'Unknown'` |
| Generated profile city and city code | A random entry from all `pycountry.subdivisions` supplies `.name` as `user_city` and `.code` as `user_city_code`; sampled independently of the country; not necessarily a city or in that country |
| Profile location fallback | Each attempt generates and looks up a country; subdivision sampling follows only if that lookup succeeds. After 100 failed/empty/`'Unknown'` attempts, all four fields become `'Unknown'` without a stage error |
| City-code API exposure | `profiles.user_city_code` exists in SQLite but is not selected or accepted by `users_route_function()` and is not returned by any HTTP endpoint |
| Profile text defaults | `user_first_name`, `user_last_name`, `user_address`, `user_city`, `user_city_code`, `user_country`, `user_country_code`, and `user_bio` default to `'Unknown'` in the schema |
| Account email default | `users.user_email` defaults to `'default@default.com'` in the schema; the generator supplies a Faker email |
| Account verification | `users.user_is_verified` is `TEXT`, defaults to `'false'`, and permits `'true'` or `'false'` when non-null; the generator randomly selects either string |
| Account status generation | The generator randomly selects `'active'`, `'suspended'`, or `'deleted'`; API queries do not filter by status |
| Post text defaults | `post_title` and `post_body` default to `'Unknown'`; the generator and post helper also use this fallback for empty text |
| Generated timestamp time zone | `Asia/Kolkata`; ISO 8601 text with a `+05:30` offset |
| Generated user/post identifier format | 16 characters from uppercase ASCII letters, lowercase ASCII letters, and digits |
| Generated profile birth-year range | `1900`–`2024`, inclusive; the upper bound is hard-coded |
| Comment text generation | `Faker.text(max_nb_chars=300)` |
| Randomness | `secrets` for identifiers, verification/account status, subdivision selection, follow pairs, post authors/visibility, reactions, and comment user/post selection; Faker for synthetic content |

There is no project-defined environment variable for either database path, random seed, time zone, Flask host, or Flask port. Support functions and database-backed API helpers accept a social-media database path directly; `db_table_create()` additionally requires a log database path. The user and post helpers both require a `records_limit` argument with no default. `users_route_function()` also accepts an optional `requested_fields` list (default `None`, meaning all 16 available fields). The HTTP list routes supply `10` when `records` is omitted; the user route omits `requested_fields` and uses the helper's full default list rather than reading `fields` from the query string. The post and profile helpers name their path parameter `database_file_path`, not `dummy_database_file_path`; `profile_route_function()` additionally requires `user_id`, supplied by the HTTP route's `userid` parameter. Both executable scripts derive their database paths from the **current working directory**, not their script locations. `createdummyrecords.py` also resolves `.env` there and provides no custom-path function or CLI. `app.py` imports its five GET helpers from `apiendpoint.getroute`, passes the social-media database path to its four data-query helpers, and passes the log path to the request logger. Its server settings are explicit `Flask.run()` arguments, not a CLI configuration interface.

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
| `GET` | `/api/users` | HTTP `200` with up to 10 records containing all 16 string-valued account/profile fields; `records` overrides the limit and `fields` is ignored |
| `GET` | `/api/posts` | HTTP `200` with up to 10 posts joined with profile names; each record contains `author`, `post_title`, and `post_body`, and `records` overrides the limit |
| `GET` | `/api/profile?userid=<user-id>` | HTTP `200` with a top-level six-field activity summary; unmatched IDs normally return `Unknown` names, empty lists, and zero counts; missing or empty `userid` returns HTTP `400` |

### `GET /` — welcome message and system information

`app.py` calls `home_route_function()` from `apiendpoint/getroute/homeroute.py` and returns its `message` and `system_info`. Illustrative response:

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

`app.py` calls `database_route_function(dummy_database_file_path)` from `apiendpoint/getroute/databaseroute.py`. The helper opens the configured SQLite file, runs `SELECT COUNT(*)` for `users`, `profiles`, `follows`, `posts`, `likes`, and `comments`, converts each count with `int(count or 0)`, closes the connection on success, and returns the counts in its internal `message` field. The route exposes that dictionary under **`records`**:

```json
{
  "records": {
    "users": 1000,
    "profiles": 1000,
    "follows": 499,
    "posts": 20000,
    "likes": 100000,
    "comments": 10000
  }
}
```

This is an illustrative response for the example configuration; the follow count varies and is at most `500`. The endpoint reports the current database contents, which can differ from `.env` if you have not regenerated after changing counts. Despite the `records` key, the values are **integer row counts**, not lists of account, profile, follow, post, reaction, or comment records. The endpoint accepts no filtering, pagination, or table-selection parameters, performs no regeneration, and runs fresh count queries on every request. Use [`GET /api/users`](#get-apiusers--user-details) for account/profile details, [`GET /api/posts`](#get-apiposts--post-details) for post details, or the [SQLite queries and export example](#queries-for-the-current-schema) for other record types and custom fields.

You can also call the helper without starting Flask or regenerating data:

```python
from apiendpoint.getroute.databaseroute import database_route_function

result = database_route_function(
    dummy_database_file_path="database/DummySocialMedia.db",
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Unlike the read-only inspection examples below, this helper uses an ordinary `sqlite3.connect()` call. If the selected file is missing but its parent exists, SQLite can create an empty file before the count query returns an error. It does not create missing tables or check database integrity.

### `GET /api/users` — user details

`app.py` reads `records` from the query string (default `"10"`), converts it with `int()`, and calls `users_route_function(dummy_database_file_path, records_limit)` from `apiendpoint/getroute/usersroute.py`. It does not pass `requested_fields`, so the helper returns its full default list of **16 account/profile fields**.

The helper validates any direct-call field selection before connecting to SQLite, joins `users` and `profiles` on `user_id`, applies a parameterized SQL `LIMIT ?`, and fetches the 16 selected columns using `sqlite3.Row`. It closes the connection on success, builds each detail dictionary with per-field defaults for SQL `NULL` or empty strings, and converts **every value to a string**. It selects the stored generated `profiles.user_birth_date` column without reconstructing or validating a Python date. The list is returned in the helper's internal `message` field and exposed by the route under **`records`**:

```json
{
  "records": [
    {
      "user_id": "AbCdEf123456GhIj",
      "user_email": "jane.doe@example.com",
      "user_is_verified": "true",
      "user_account_status": "active",
      "user_first_name": "Jane",
      "user_last_name": "Doe",
      "user_name": "janedoe",
      "user_birth_day": "15",
      "user_birth_month": "6",
      "user_birth_year": "1995",
      "user_birth_date": "15-Jun-1995",
      "user_address": "123 Example Street",
      "user_city": "California",
      "user_country": "United States",
      "user_country_code": "USA",
      "user_bio": "Fictional profile text."
    }
  ]
}
```

This example shows one fictional record, not the complete record list. A successful fresh run with `USERS_COUNT=1000` returns 10 records for `/api/users`, or up to 25 for `/api/users?records=25`. Every HTTP record contains exactly these 16 fields:

| Field | Source | JSON value and fallback |
| --- | --- | --- |
| `user_id` | `users.user_id` | String; fallback `"Unknown"` |
| `user_email` | `users.user_email` | String; fallback `"default@default.com"` |
| `user_is_verified` | `users.user_is_verified` | String; generated values `"true"` or `"false"`; fallback `"false"` |
| `user_account_status` | `users.user_account_status` | String; generated values `"active"`, `"suspended"`, or `"deleted"`; fallback `"active"` |
| `user_first_name` | `profiles.user_first_name` | String; fallback `"Unknown"` |
| `user_last_name` | `profiles.user_last_name` | String; fallback `"Unknown"` |
| `user_name` | `profiles.user_name` | String; stored generated username; fallback `"Unknown"` |
| `user_birth_day` | `profiles.user_birth_day` | String, such as `"15"`; fallback `"1"` |
| `user_birth_month` | `profiles.user_birth_month` | String, such as `"6"`; fallback `"1"` |
| `user_birth_year` | `profiles.user_birth_year` | String, such as `"1995"`; fallback `"1900"` |
| `user_birth_date` | `profiles.user_birth_date` | String with fixed English month abbreviation, such as `"15-Jun-1995"`; fallback `"01-Jan-1900"` |
| `user_address` | `profiles.user_address` | String; fallback `"Unknown"` |
| `user_city` | `profiles.user_city` | String; generated from a pycountry subdivision name, not necessarily a city or in `user_country`; fallback `"Unknown"` |
| `user_country` | `profiles.user_country` | String; fallback `"Unknown"` |
| `user_country_code` | `profiles.user_country_code` | String; ISO 3166-1 alpha-3 code when lookup succeeds; fallback `"Unknown"` |
| `user_bio` | `profiles.user_bio` | String; fallback `"Unknown"` |

Fallbacks apply only when the selected value is SQL `NULL` or an empty string, not to every false-like value; for example, an integer `0` from an older database is serialized as `"0"`, not replaced or normalized to `"false"`. Birth-date components are JSON strings, not numbers, and verification is a JSON string, not a boolean. The response does **not** include `user_city_code`, internal row IDs, password hashes, or timestamps. Adding the city-code column to the schema did not expand this fixed 16-field response. Copy a returned `user_id` into [`/api/profile?userid=<user-id>`](#get-apiprofile--profile-lookup-by-user-id) for that user's authored posts, activity counts, and following, or use SQLite for additional fields. The inner join omits accounts without a matching profile. If the tables exist but there are no matching rows, the route returns HTTP `200` with `{"records": []}`; missing tables instead produce an error.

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

**HTTP field selection is not supported.** `app.py` does not read or validate `fields`; it uses the helper's default of all 16 account/profile fields. For example:

```bash
curl 'http://127.0.0.1:5000/api/users?records=1&fields=user_first_name'
```

This still returns all 16 fields per matching record, not just `user_first_name`.

| Request | Current behavior |
| --- | --- |
| `/api/users` or `/api/users?fields=` | Returns all 16 account/profile fields per matching record |
| `/api/users?fields=user_first_name` | Ignores `fields` and returns all 16 account/profile fields |
| `/api/users?fields=,` or `/api/users?fields=%20` | Ignores `fields`; does not return empty objects |
| `/api/users?fields=user_id`, `/api/users?fields=user_email`, or `/api/users?fields=*` | Ignores `fields` regardless of whether the names are supported by the Python helper; returns all 16 fields without HTTP field-validation errors |

Field selection remains available **only through direct Python calls** to the helper, using `requested_fields`. Its default field list is ordered as in the table above, and direct-call subsets retain the first occurrence of each requested name. Flask may sort JSON keys during serialization, so clients should use names rather than rely on HTTP key order.

The route does not regenerate data or enforce account status, authentication, or access-control rules. `/api/posts` returns post details, and [`/api/profile`](#get-apiprofile--profile-lookup-by-user-id) returns activity for a single user ID. There are no dedicated follow, reaction, or comment HTTP endpoints; the profile summary includes followed-user names and counts of reactions/comments made by the user, not full relationship or comment records.

You can also call the helper without starting Flask or regenerating data:

```python
from apiendpoint.getroute.usersroute import users_route_function

result = users_route_function(
    dummy_database_file_path="database/DummySocialMedia.db",
    records_limit=10,
    requested_fields=["user_first_name", "user_country_code"],
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

The direct helper requires `dummy_database_file_path` and `records_limit`; it does not supply the HTTP record-limit default or parse a query string. For direct calls, pass an integer `records_limit`; the same SQLite zero/negative-limit behavior applies. Omit `requested_fields` or pass `None` for all 16 fields, pass a list of exact, case-sensitive names from the table above for a subset, or pass `[]` for an empty dictionary per matching row. Duplicates are removed while retaining the first occurrence. The helper does not split comma-separated strings or trim field names.

`user_id`, `user_email`, `user_is_verified`, `user_account_status`, and `user_birth_date` are valid direct-call field names, alongside the other fields listed above. Names outside this 16-field list, including `user_city_code`, `user_password_hash`, `row_created_at`, `id`, and `user_age`, return an `ERROR` at helper step `"3"` **before any database connection**. There are no aliases or wildcard support. Selecting a subset happens after the fixed 16-column query and full detail construction; it does not reduce SQL query work, and even `requested_fields=[]` still queries all 16 columns. These direct-call behaviors are not exposed by the current HTTP route.

Like `database_route_function()`, this helper uses an ordinary SQLite connection rather than read-only mode. A missing database file can be created empty if its parent directory exists; the helper then returns an error because the required tables are absent. It does not create tables, insert records, or check database integrity.

### `GET /api/posts` — post details

`app.py` reads `records` from the query string (default `"10"`), converts it with `int()`, and calls `post_route_function(database_file_path, records_limit)` from `apiendpoint/getroute/postroute.py`. The helper joins `posts` and `profiles` on `user_id`, applies a parameterized SQL `LIMIT ?`, fetches the selected rows, and closes the connection on success. It returns the detail list in its internal `message` field; the route exposes it under **`records`**:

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
from apiendpoint.getroute.postroute import post_route_function

result = post_route_function(
    database_file_path="database/DummySocialMedia.db",
    records_limit=10,
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required; the default limit of `10` belongs to the HTTP route, not the helper. Use the keyword **`database_file_path`**, not `dummy_database_file_path`, and pass an integer `records_limit`. Direct helper calls do not log requests. Like the other database-backed helpers, this function uses an ordinary SQLite connection rather than read-only mode: a missing file can be created empty if its parent exists, then the query fails because the tables are absent. It does not initialize tables or check database integrity.

### `GET /api/profile` — profile lookup by user ID

`app.py` reads the required `userid` query parameter and calls `profile_route_function(database_file_path, user_id)` from `apiendpoint/getroute/profileroute.py`. The helper returns a **six-field user activity summary**, not the account/profile-detail projection returned by `/api/users`. The route serializes the helper's `message` dictionary **directly as the top-level JSON object**, without a `records` or `message` wrapper:

```bash
curl 'http://127.0.0.1:5000/api/profile?userid=AbCdEf123456GhIj'
```

Replace the illustrative ID above with an actual `users.user_id` from the current dataset. For a matching user who has authored one post, made four reactions and three comments, and follows two accounts, an illustrative HTTP `200` response is:

```json
{
  "user_first_name": "Jane",
  "user_last_name": "Doe",
  "posts": [
    {
      "post_title": "An illustrative fictional post title",
      "post_body": "First fictional paragraph.\n\nSecond fictional paragraph."
    }
  ],
  "total_likes": 4,
  "total_comments": 3,
  "following": ["Bob Smith", "Alice Jones"]
}
```

All six top-level fields are always returned together, with mixed JSON types:

| Field | JSON type | Source and fallback |
| --- | --- | --- |
| `user_first_name` | String | `profiles.user_first_name` for the requested joined account/profile; SQL `NULL` or an empty string becomes `"Unknown"` |
| `user_last_name` | String | `profiles.user_last_name`; SQL `NULL` or an empty string becomes `"Unknown"` |
| `posts` | Array of objects | All authored posts, each containing string-valued `post_title` and `post_body`; empty/SQL `NULL` text becomes `"Unknown"`; no authored posts produces `[]` |
| `total_likes` | Integer | `COUNT(*) FROM likes WHERE user_id = ?`; includes both `Like` and `Dislike` reactions **made by the user**, not reactions received by their posts |
| `total_comments` | Integer | `COUNT(*) FROM comments WHERE user_id = ?`; comments **made by the user** on any post, not comments received by their posts |
| `following` | Array of strings | Display names of accounts the requested user follows, each formatted as title-cased first and last names joined by one space; missing/empty name components become `"Unknown"` |

The helper performs three queries, opening and closing a separate SQLite connection for each on success:

1. Join `users` and `profiles` on `user_id`, then **left join** `posts` by author and fetch all rows for `WHERE u.user_id = ?`. Names come from the first joined row and retain their stored capitalization. The left join keeps a matching user even if they have no posts. A row with both `post_title` and `post_body` SQL `NULL` is omitted from `posts`; if at least one is non-null, it becomes a post object with per-field fallbacks.
2. Count rows in `likes` and `comments` independently using the requested `user_id`. The count queries do not require a matching account/profile or join to the user's authored posts.
3. Join `follows` to the **followed user's** profile, selecting rows where `follower_user_id = ?`. `following` lists people the user follows, **not** their followers. Follows without a matching target profile are omitted; names are not unique identifiers and different accounts can produce the same display name.

All six social-media tables must exist, even when the ID is unmatched or no activity exists. There is no explicit ordering, pagination, or limit on `posts` or `following`; `records` does not truncate these lists. The three connections do not provide one shared snapshot, so concurrent changes can produce a summary assembled from different database states.

The response does **not** include email, username, birth dates/components, address, city, country/code, bio, user/post IDs, account/verification status, timestamps, follower counts, full reaction/comment records, or post visibility. It does not select or reconstruct birth dates, so malformed stored date components do not by themselves cause profile-summary errors. Use [`GET /api/users`](#get-apiusers--user-details) for account/profile details or SQLite for additional data.

#### The `userid` query parameter

| Request | Current behavior |
| --- | --- |
| `/api/profile?userid=<existing-user-id>` | Returns HTTP `200` with names, all authored posts, reaction/comment counts, and followed-user names |
| `/api/profile` or `/api/profile?userid=` | Returns HTTP `400` with `Missing userid Parameter; Provide A Valid User Identifier.` before calling the helper |
| `/api/profile?userid=<unmatched-user-id>` | Returns HTTP `200` with `"Unknown"` names and `posts: []`; activity counts and following are still queried independently and are normally zero/empty in a consistent generated dataset; **not** HTTP `404` |
| `/api/profile?userid=abc` or `/api/profile?userid=%20` | Accepts the nonempty value without length/format validation or whitespace trimming; returns the placeholder object when no row matches |
| `/api/profile?user_id=<existing-user-id>` | Returns HTTP `400`; the HTTP parameter name is exactly `userid`, not `user_id` |
| `/api/profile?userid=<existing-user-id>&records=0&fields=user_name` | Ignores `records` and `fields` and still returns the complete six-field activity summary, including all authored posts |

An unmatched ID with no associated reaction, comment, or joined follow rows returns this complete HTTP `200` body:

```json
{
  "user_first_name": "Unknown",
  "user_last_name": "Unknown",
  "posts": [],
  "total_likes": 0,
  "total_comments": 0,
  "following": []
}
```

Only presence and nonemptiness are checked by the route; it does not validate the generated 16-character ID format. Matching uses the stored user ID, not the generated username or email. An account without a matching profile gets `"Unknown"` names and no posts, but its reaction/comment counts and following can still be present. Because the application does not enable foreign-key enforcement, orphaned activity rows can likewise produce nonzero counts or followed-user names for a nonexistent ID. Database/query errors return HTTP `500` rather than silently returning a partial summary. The route does not regenerate data, authenticate callers, filter by account status, or enforce post visibility. Query parameters other than `userid` are ignored by the response logic but included in the request-log attempt.

#### Obtain an ID from the current dataset

`/api/users` includes `user_id`, so after starting the API you can request one record and copy its ID:

```bash
curl 'http://127.0.0.1:5000/api/users?records=1'
```

`/api/profile` itself does not return `user_id`. To obtain an ID without starting Flask, run this read-only query from the repository root after successful generation:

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
from apiendpoint.getroute.profileroute import profile_route_function

result = profile_route_function(
    database_file_path="database/DummySocialMedia.db",
    user_id="AbCdEf123456GhIj",  # Replace with an ID from the current dataset.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required. The Python keyword is **`user_id`**, whereas the HTTP query parameter is **`userid`**; use **`database_file_path`**, not `dummy_database_file_path`. The helper itself does not perform the route's missing/empty-ID validation: with the required tables present, passing an unmatched value, including an empty string, returns `SUCCESS` with `"Unknown"` names, no posts, and independently queried counts/following in `message`. Direct helper calls do not write request logs.

Like the other database-backed helpers, it uses ordinary SQLite connections rather than read-only mode. A missing file can be created empty if its parent exists, then the first query fails because the required tables are absent. It does not create tables or check database integrity.

### HTTP errors and server settings

Both `/api/users` and `/api/posts` return HTTP `400` before calling their helpers when `records` cannot be parsed as an integer:

```json
{
  "message": "Invalid \"records\" Parameter; It Must Be An Integer."
}
```

Neither list route validates the `fields` query parameter; it is ignored, so even unsupported names do not produce an HTTP field-validation error. The user helper can return `Invalid field(s): ['user_password_hash']` for an invalid `requested_fields` list in a direct Python call, but the HTTP route omits field selection and uses the helper's valid default list of 16 fields.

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

`db_table_create(dummy_database_file_path, log_database_file_path)` initializes `server_log` in the separate log database before creating the six social-media tables. `app.py` uses `log/ServerLog.db` and calls `write_server_log()` before returning each explicitly handled response from `/`, `/database`, `/api/users`, `/api/posts`, and `/api/profile`, including HTTP `400` validation failures and HTTP `500` errors. Each call supplies JSON-serialized request/response headers and the serialized response body's byte count, in addition to the original request metadata. An unmatched profile lookup is logged with status `200`; missing/empty `userid` is logged with status `400`.

### Recorded metadata

| Column | SQLite type | Value written by `app.py` or the logging helper |
| --- | --- | --- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `method` | `TEXT` | `request.method`; schema allows only `GET` or `POST` |
| `request_http_headers` | `TEXT` | `json.dumps(dict(request.headers))`; schema default is `'{}'` |
| `endpoint` | `TEXT` | `request.path`, such as `/api/users`, `/api/posts`, or `/api/profile` |
| `parameter` | `TEXT` | `urlencode(request.args)`, without a leading `?`; an empty string when no query parameters are present |
| `status_code` | `INTEGER` | The route's response status; schema allows only `200`, `400`, or `500` |
| `response_http_headers` | `TEXT` | `json.dumps(dict(response[0].headers))`; schema default is `'{}'` |
| `response_size_in_bytes` | `INTEGER` | `len(response[0].get_data())`; schema default is `0`; the logger applies `int()` before insertion |
| `client_ip` | `TEXT` | `request.remote_addr`, or `'unknown'` if absent |
| `row_inserted_at` | `TEXT` | Time-zone-aware ISO 8601 timestamp in `Asia/Kolkata` |

All columns except `id` are `NOT NULL`. The log table has no foreign keys or relationship to the synthetic accounts. The query string is re-encoded from parsed arguments, not stored as the original raw URL; repeated query keys are not preserved as a complete multi-value list. The client IP is the connection address seen by Flask; the application does not configure proxy-header handling.

Header values are stored as JSON **text**, not separate header rows. Use `json.loads()` to inspect them as dictionaries. Converting headers to `dict` does not preserve repeated header values as a complete multi-value list. Headers are captured inside the route, before any later response processing by Flask or middleware. The schema does not validate JSON syntax or impose a non-negative check on response size; direct callers are responsible for supplying sensible values.

`response_size_in_bytes` measures the body bytes returned by `get_data()`, not the number of Python characters, records, database bytes, or the full HTTP message size. It excludes HTTP headers and transport overhead and does not measure bytes actually delivered to a client. Neither request nor response bodies are saved in the log.

### Compatibility with older log databases

An older `server_log` table may lack `request_http_headers`, `response_http_headers`, and `response_size_in_bytes`. Restarting `app.py` or calling `db_table_create()` again does **not** add them: schema initialization uses `CREATE TABLE IF NOT EXISTS`, not migrations. The updated logger's insert will return an error against that old schema, and the routes will silently ignore it even when the HTTP response succeeds.

Stop the server, back up the log database, and inspect `PRAGMA table_info(server_log);` before upgrading. To preserve an otherwise compatible old log table, run only the statements for columns that are missing, once each, against the backed-up `log/ServerLog.db` using a SQLite client:

```sql
ALTER TABLE server_log ADD COLUMN request_http_headers TEXT NOT NULL DEFAULT '{}';
ALTER TABLE server_log ADD COLUMN response_http_headers TEXT NOT NULL DEFAULT '{}';
ALTER TABLE server_log ADD COLUMN response_size_in_bytes INTEGER NOT NULL DEFAULT 0;
```

Existing rows receive the defaults; their original headers and response sizes cannot be recovered from those placeholders. Do not rerun an `ADD COLUMN` statement for a column that already exists. Alternatively, use fresh database paths for experiments. Running `createdummyrecords.py` creates the current schema by deleting **both** application databases, so it is not a log-only upgrade or a way to preserve previous records.

### Retention and limitations

- **Logs survive server restarts but are removed by a successful generator reset:** `app.py` appends to the existing log database without resetting it. Running `createdummyrecords.py` attempts to delete both database files before schema initialization, including all request logs. The two deletions share one `try` block: failure deleting the social-media database skips deletion of the log database, and either existing file can survive a failed reset. Calling `db_table_create()` alone uses `CREATE TABLE IF NOT EXISTS` and preserves existing log rows; it is the standalone generator's reset, not the initializer, that removes them. There is no rotation, pruning, migration, or log-viewing HTTP endpoint.
- **Logging is synchronous:** each call opens a SQLite connection, inserts one row including headers and response-body size, commits, and closes the connection on success. It does not store request/response bodies, request duration, or startup/generation diagnostics.
- **Failures are not surfaced by the routes:** `write_server_log()` returns `None` on success or an `ERROR` dictionary on failure. `app.py` does not inspect this return value, so a returned logging error does not change the response or print a logging diagnostic. Missing logs do not necessarily mean the request failed.
- **Failed inserts can affect later log writes:** the logger returns from its insertion-error handler without explicitly rolling back or closing the SQLite connection. A constraint failure, including an automatic `HEAD` request rejected by the method check, can retain a write lock until that connection is cleaned up. Subsequent GET requests can still return successful HTTP responses while their log writes fail with `database is locked`. Cleanup timing is not guaranteed; stopping and restarting the server process releases its connections without resetting the databases.
- **This is not a complete access log:** Flask-generated responses outside these handlers, such as `404`, `405`, and automatic `OPTIONS`, are not logged here. Flask automatically permits `HEAD` for GET routes, but its logging attempt fails the table's method check. No POST route is registered even though the log schema permits `POST`.
- **No automatic initialization by the logger:** direct `write_server_log()` calls require an existing parent directory and `server_log` table. A missing file can be created empty by SQLite before insertion fails with `no such table: server_log`.
- **Treat logs as sensitive local data:** request parameters, client IP addresses, and request/response headers are retained in plaintext without redaction. Headers can include `Authorization`, `Cookie`, or `Set-Cookie` values when present. Avoid sending real credentials to this development API or placing secrets in query strings, and manage access and retention yourself.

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
        SELECT method, request_http_headers, endpoint, parameter, status_code,
               response_http_headers, response_size_in_bytes, client_ip, row_inserted_at
        FROM server_log
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()
    for row in rows:
        print(row)
PY
```

The read-only connection refuses to create a missing log file. This query requires the current log schema; inspect or migrate an older table as described above if the new columns are missing. For a direct logging call after initializing both schemas:

```python
import json

from log.writeserverlog import write_server_log

response_body = json.dumps({"records": []}).encode("utf-8")
result = write_server_log(
    log_database_file_path="log/ServerLog.db",
    request_method="GET",
    request_http_headers=json.dumps({"Accept": "application/json"}),
    request_path="/api/users",
    request_parameter="records=1",
    response_status_code=200,
    response_http_headers=json.dumps({
        "Content-Type": "application/json",
        "Content-Length": str(len(response_body)),
    }),
    response_size_in_bytes=len(response_body),
    client_ip="127.0.0.1",
)
if result is not None:
    raise RuntimeError(result["message"])
```

This example records illustrative response metadata; it does not send an HTTP request or save `response_body`. All nine logger arguments are required, including both header strings and the integer size. Schema defaults do not supply Python arguments. Direct callers serialize headers themselves; the helper stores the supplied strings without parsing or redacting them.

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
| `user_is_verified` | `TEXT` | Default `'false'`; allowed non-null values: `'true'`, `'false'` |
| `user_account_status` | `TEXT` | Default `'active'`; allowed non-null values: `'active'`, `'suspended'`, `'deleted'` |

The email check only verifies the presence of `@`; it is not comprehensive email validation, and duplicate emails are allowed. Verification and account-status fields have defaults and checks, but are not declared `NOT NULL`. Verification values are lowercase strings, not integer flags or JSON booleans. The user-list helper substitutes `'false'` and `'active'` for missing verification and account-status values, respectively; it does not migrate older integer verification values.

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
| `user_country` | `TEXT` | Required; default `'Unknown'` |
| `user_country_code` | `TEXT` | Required; default `'Unknown'`; the generator supplies an ISO 3166-1 alpha-3 code when lookup succeeds |
| `user_city` | `TEXT` | Required; default `'Unknown'`; the generator supplies a pycountry subdivision name, not necessarily a city |
| `user_city_code` | `TEXT` | Required; default `'Unknown'`; the generator supplies the same subdivision's code, such as `US-CA` |
| `user_bio` | `TEXT` | Required; default `'Unknown'` |

The generated username expression is:

```sql
lower(user_first_name || coalesce(user_last_name, ''))
```

There is no inserted separator between the two names, and no uniqueness constraint on the resulting `user_name`.

SQLite computes `user_birth_date` with `printf('%02d-%s-%04d', ...)`, using the day, a `CASE` mapping of months `1`–`12` to `Jan`–`Dec`, and the year. For example, components `15`, `6`, and `1995` produce `15-Jun-1995`. Both `user_name` and `user_birth_date` are **stored generated columns**: omit them from manual `INSERT` and `UPDATE` assignments and supply or update their source columns instead. SQLite recalculates the generated values when their source values change.

Birth-date checks validate individual components, not complete calendar dates. A manual date such as 31 February can be stored and formatted as `31-Feb-1995`. The user-list helper returns the stored components and formatted date without calendar validation, so it can return that invalid date with HTTP `200`. The profile-summary helper does not select or validate birth dates. There is no stored `user_age` column.

`user_country_code` is an ordinary writable text column, not a generated column or foreign key. The schema does not validate ISO membership, code length, or agreement with `user_country`; the generator performs the lookup in Python. Country codes are exposed by `/api/users`, but not by `/api/profile`.

`user_city` and `user_city_code` are also ordinary writable text columns. The generator takes a name/code pair from `pycountry.subdivisions`, which describes ISO 3166-2 subdivisions such as states, provinces, and districts, rather than a city directory. It does not constrain the subdivision to the generated country; for example, a profile's country code and the prefix of its subdivision code may differ. The schema enforces neither code membership nor geographic consistency. `/api/users` returns `user_city` but not `user_city_code`; the direct user helper also rejects `user_city_code` as a requested field. Query SQLite to inspect the stored subdivision code.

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

**Accounts:** for each requested user, it generates a unique 16-character ID, checking for collisions in `users`; generates an email using `Faker()` with its default locale; hashes the **user ID itself** with Argon2; randomly selects verification text `'true'` or `'false'` and account status `'active'`, `'suspended'`, or `'deleted'`; and supplies a `row_created_at` timestamp. The account insertion loop is then committed. `'deleted'` is a stored status only: it does not remove the account, prevent profile/content generation, or exclude the account from API queries.

**Profiles:** it fetches **all** IDs from `users`, then generates a first/last name, birth-date components, street address, country name/code, subdivision name/code, and bio for each. Birth years range from **1900 to 2024**, inclusive, with month lengths and leap years taken into account; there is no adult-age restriction or stored age. Bios use `Faker.text(max_nb_chars=200)` with newlines replaced by spaces. Each profile gets its own timestamp, and SQLite computes `user_name` from the two names and `user_birth_date` from the date components. Neither generated column is supplied in the insert. The profile insertion loop is committed separately.

For each profile, location generation makes **up to 100 attempts**. Each attempt calls `Faker.country()` and resolves that name with `pycountry.countries.lookup(...).alpha_3`. **Only if country lookup succeeds** does it rebuild the list of **all** `pycountry.subdivisions` and independently choose a random entry using `secrets.choice(list(...))`. The subdivision's `.name` and `.code` are stored as `user_city` and `user_city_code`. A country-generation or lookup exception skips subdivision sampling and starts the next attempt. A later exception, an empty value, or a literal `'Unknown'` in any of the four location fields also starts a new attempt from country generation. After 100 unsuccessful attempts, **all four values become `'Unknown'`**, and profile generation continues without reporting a location error. Successful lookups preserve the original Faker country name rather than replacing it with pycountry's canonical name. Empty generated first/last names, street addresses, and bios separately fall back to `'Unknown'`.

Despite the column names, subdivisions are **not necessarily cities**, and the selected subdivision is **not filtered by the selected country**. Street addresses are also generated independently. The stored country/code pair and subdivision/name code pair can each be valid while the complete address is geographically inconsistent. The API continues to expose `user_city` and `user_country_code` in its 16-field user response, but not `user_city_code`.

The password hasher uses these parameters:

| Parameter | Value |
| --- | --- |
| `time_cost` | `3` |
| `memory_cost` | `65536` KiB, approximately 64 MiB |
| `parallelism` | `4` |
| `hash_len` | `32` bytes |
| `salt_len` | `16` bytes |

The default `PasswordHasher` algorithm is Argon2id. The resulting encoded hash is stored, not a plaintext password; however, its input is the publicly stored user ID, so this is **not a secure real-account credential design**.

**Output and cleanup:** after committing accounts, the function itself prints `SUCCESS - <user_count> User(s) Records Generated And Inserted Successfully`. After committing profiles, it deletes the fetched user-ID list and calls `gc.collect()`, then returns success at step `"8"` with `<user_count> Profile(s) Records Generated And Inserted Successfully`. The main script prints that returned profile message. Cleanup can return an error at step `"7"` after both insertion phases have already committed; it does not roll them back.

**Rerun behavior:** this is not an upsert. On a fresh schema, one successful call creates the requested accounts and matching profiles. Calling it again on a populated database commits new accounts first, then attempts to create profiles for every account, including those already profiled. This can fail on `profiles.user_id` uniqueness and leave the newly committed accounts without profiles. The returned profile success message reports the requested user count, not an independent count of inserted profiles; the earlier account success print can still appear before a profile error.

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

For both the example configuration and the unconfigured script fallbacks, this is `min(100000, 1000 × 20000) = 100,000` reaction rows, or 0.5% of the 20,000,000 possible pairs. A target of `20000000` or more produces all 20,000,000 possible pairs with those user/post counts, which is much more expensive. Existing `.env` or process overrides can change these counts. The target includes both reaction statuses and is not a per-post or per-user quota. Comments are generated separately in the next stage.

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

### Post-commit memory cleanup

All five record generators explicitly delete selected in-memory ID lists and call `gc.collect()` after committing and closing their insertion connections. Follow generation also records the actual pair count before deleting its pair set. This is not streaming or a guarantee that every temporary object or failed connection has been released: reactions retain their pair set until the function exits, and large lists/sets are still built during generation.

Each cleanup block has its own diagnostic stage. An error there can return `ERROR` **after the database writes have committed**; it does not undo the records. The current cleanup and success stages are:

| Generator | Cleanup `step` | Success `step` | Returned success `message` |
| --- | --- | --- | --- |
| `users_generator()` | `"7"` | `"8"` | `<user_count> Profile(s) Records Generated And Inserted Successfully` |
| `followers_generation()` | `"5"` | `"6"` | `<actual-follow-count> Follower(s) Generated And Inserted Successfully` |
| `posts_generator()` | `"6"` | `"7"` | `<post_count> Post(s) Generated And Inserted Successfully` |
| `post_likes()` | `"6"` | `"7"` | `<actual-reaction-count> Post Like(s) Generated And Inserted Successfully` |
| `comments_generator()` | `"7"` | `"8"` | `<comment_count> Comment(s) Generated And Inserted Successfully` |

## Response contract and error handling

The schema initializer and all generator functions return the same four string-valued fields. The standalone `createdummyrecords.py` script prints these results; it does not itself return a result dictionary or expose a pipeline function. The API helpers use the same metadata fields: `home_route_function()` additionally returns a `system_info` dictionary on success, `database_route_function()` returns a `dict[str, int]` of table counts in `message`, the user/post helpers return a `list[dict[str, str]]` of details in `message`, and `profile_route_function()` returns a six-field dictionary with string names, a list of post dictionaries, integer activity counts, and a list of followed-user names in `message`. An unmatched profile uses `'Unknown'` names and no posts, while counts/following are independently queried. `write_server_log()` returns this four-field error shape on failure but `None`, not a success dictionary, on success:

| Field | Meaning |
| --- | --- |
| `status` | `"SUCCESS"` or `"ERROR"` |
| `file_name` | Logical component identifier, such as `"DB-Table-Create"` |
| `step` | Numbered processing stage, represented as a string |
| `message` | Success description or error message; a table-count dictionary, user/post-detail list, or single profile dictionary on successful database-backed helper calls |

These are **internal function results**, not HTTP response bodies. `app.py` maps successful home results to `{"message": "...", "system_info": {...}}`, successful database results to `{"records": {...}}`, successful user/post-detail results to `{"records": [...]}`, successful profile results directly to the six-field activity object (without a wrapper), and API helper failures or other caught route exceptions to `{"message": "..."}` with HTTP `500`. Invalid `records` query values on either list endpoint and missing/empty profile `userid` return the same message-only shape with HTTP `400`. The user route does not parse `fields`; invalid `requested_fields` lists only produce field-validation errors in direct helper calls. An unmatched profile ID returns an activity summary with `Unknown` names and no posts with HTTP `200`. Returned logging errors are ignored by `app.py` and do not alter these responses. See [HTTP endpoints](#http-endpoints) for the public response shapes.

The standalone script's final output line is `SUCCESS - Dummy Records Created Successfully`, not a JSON response. It is printed even after earlier errors, so it is not a reliable completion signal.

Example schema-creation response:

```json
{
  "status": "SUCCESS",
  "file_name": "DB-Table-Create",
  "step": "10",
  "message": "Tables Created Successfully"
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
- Record generators perform memory cleanup after committing their inserts; a cleanup-stage error can therefore accompany already stored records. `users_generator()` also prints account success before generating profiles, so an early success print is not proof of complete account/profile generation.
- Stage numbers are diagnostic labels, not a stable interface. Comment insertion errors now return step `"6"`, cleanup errors step `"7"`, and success step `"8"`; read the component and message together when diagnosing errors.

The current API helper component identifiers and success stages are:

| Helper | `file_name` | Success `step` | Route diagnostic label |
| --- | --- | --- | --- |
| `home_route_function()` | `Home-Route-Function` | `"3"` | `App:S5` |
| `database_route_function()` | `Database-Route-Function` | `"4"` | `App:S6` |
| `users_route_function()` | `Users-Route-Function` | `"6"` | `App:S7` |
| `post_route_function()` | `Post-Route-Function` | `"5"` | `App:S8` |
| `profile_route_function()` | `Profile-Route-Function` | `"7"` | `App:S9` |

`users_route_function()` uses `"1"` for imports, `"2"` for the database path, `"3"` for requested-field validation, `"4"` for the database query, and `"5"` for full detail construction and field selection. Field-validation errors contain a string `message`; successful calls contain a list-valued `message`.

`post_route_function()` uses `"1"` for imports, `"2"` for the database path, `"3"` for the joined post/profile query, and `"4"` for detail construction. It returns a list-valued `message` on success. `profile_route_function()` uses `"1"` for imports, `"2"` for the database path, `"3"` for the joined account/profile/authored-post query, `"4"` for reaction/comment counts, `"5"` for followed-user details, and `"6"` for building the activity dictionary. It returns a dictionary-valued `message` at success step `"7"`.

`home_route_function()` uses `"1"` for imports and `"2"` for system-information collection. `database_route_function()` uses `"1"` for imports, `"2"` for the database path, and `"3"` for the six table-count queries. Server startup is labeled `App:S10`.

The standalone generator labels its final print block `S12`; this is not a returned function stage. Its schema/user/follow/post/reaction/comment calls are labeled `S6`–`S11`. In `db_table_create()`, log-table creation is stage `"3"`, the six social-media tables occupy stages `"4"`–`"9"`, and success is stage `"10"`. `write_server_log()` reports `"1"` for import errors, `"2"` for path/timestamp errors, and `"3"` for insertion errors, with `file_name: "Write-Server-Log"`.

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

With positive user/post counts and non-negative follow/reaction/comment counts, a successful fresh full-pipeline run should report `USERS_COUNT` rows in both `users` and `profiles`, a variable follow count no greater than `FOLLOWERS_COUNT`, `POSTS_COUNT` posts, `min(LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` reactions, `COMMENTS_COUNT` comments, `Integrity: ok`, and an empty foreign-key violation list. Both `.env.example` copied to `.env` and the unconfigured script fallbacks select 1,000 users, 1,000 profiles, up to 500 follows, 20,000 posts, 100,000 reactions, and 10,000 comments, provided there are no process overrides. An existing `.env` can select different counts. A database created only by `db_table_create()` has zero rows in all six tables.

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

`table_xinfo` includes the generated `user_name` and `user_birth_date` columns, unlike `table_info`; it also shows the ordinary `user_country_code` and `user_city_code` columns and current defaults. The foreign-key check inspects stored relationships; it does not enable enforcement on application connections.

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
    p.user_city_code,
    p.user_country,
    p.user_country_code,
    u.user_account_status
FROM users AS u
JOIN profiles AS p ON p.user_id = u.user_id
ORDER BY u.id;
```

This query includes the stored generated birth date and country code, both also exposed by `/api/users`, and the subdivision code `user_city_code`, which is **not** exposed by the API. `/api/profile` returns activity instead and omits all three fields. `user_country_code` contains a three-letter ISO 3166-1 code, and `user_city_code` contains an ISO 3166-2 subdivision code such as `US-CA`, when location generation succeeded. Both codes become `'Unknown'` if all 100 location attempts fail. A valid subdivision code is not guaranteed to belong to `user_country`.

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

`GET /api/users` exposes 16 fixed account/profile fields, including `user_id`, with a configurable `records` limit. `GET /api/profile?userid=<user-id>` exposes names, authored posts, counts of reactions/comments made by the user, and followed-user names as a top-level six-field object. `GET /api/posts` exposes author names, titles, and bodies with a configurable `records` limit, while `GET /database` exposes table counts. No HTTP endpoint supports field selection. For additional fields, sorting, pagination, other tables, or file exports, query SQLite and serialize the results with Python's standard library. This read-only example prints a custom three-field projection of up to 10 accounts in an explicit order, without exposing password hashes:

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
| `createdummyrecords.py` takes a long time | Argon2 hashing, post text generation, large reaction targets, and comment volume can be expensive, especially near the full reaction-pair count. The current example and fallbacks both request 1,000 users, 20,000 posts, 100,000 reactions, and 10,000 comments; an older `.env` can still request much larger counts. Use all five smaller trial counts on the generator command; starting `app.py` alone does not run generation. |
| The generator prints errors followed by `SUCCESS - Dummy Records Created Successfully`, or exits normally despite errors | The script continues after errors and prints its final line unconditionally. Check every stage's output and validate table counts and integrity. The separate-dataset example stops on the first error. |
| An account success line appears before a profile error | `users_generator()` commits accounts and prints their success before generating profiles. Its returned success message describes profiles only; inspect the subsequent result and both tables. Account insertion is not rolled back by a profile failure. |
| A generator returns a cleanup-stage error but records exist | Cleanup runs after the insertion commit. Consult the [cleanup-stage table](#post-commit-memory-cleanup), inspect table counts, and do not blindly rerun non-idempotent generators against the same database. |
| Changing `.env` or setting count variables on `app.py` does not change the dataset | Expected: only `createdummyrecords.py` reads generation counts. Back up both databases, stop the server, and run the generator with the desired counts before restarting the API. |
| `GET /` returns host details rather than generated records | Expected: it returns a welcome `message` and `system_info` for the server machine. Use `GET /database` for table counts, `GET /api/users` for user details, `GET /api/posts` for post details, or the SQLite inspection/export examples for other records. |
| `GET /` returns HTTP `500` | Inspect the `Home-Route-Function` component/step and response message. Ensure `psutil` is installed and the host permits memory and root-filesystem information collection. |
| `GET /database` returns numbers rather than record lists | Expected: its `records` field contains per-table integer row counts. Use `GET /api/users` for joined account/profile details or `GET /api/posts` for posts with author names, titles, and bodies. |
| `GET /database` returns HTTP `500` | Inspect the console's `Database-Route-Function` component/step and the response's `message`. Verify the configured file exists and contains all six tables. A missing file can be created empty by SQLite before the query fails. |
| `GET /api/users` returns HTTP `400` | Supply an integer `records` query parameter or omit it for the default of `10`. Empty, decimal, and non-numeric values are rejected with `Invalid "records" Parameter; It Must Be An Integer.` |
| `GET /api/users` returns HTTP `500` | Inspect the console's `Users-Route-Function` component/step and the response's `message`. Database errors occur at step `"4"`; verify `users`, `profiles`, and all 16 selected columns exist, including `user_birth_date` and `user_country_code`. The route ignores `fields` and does not reconstruct dates. A missing file can be created empty before a query fails, and integers outside SQLite's supported binding range can also fail. |
| `GET /api/users` returns only 10 records | Expected: the route defaults to `records=10`. Request a different positive limit, such as `/api/users?records=25`; the default limits the response, not the generated user count. |
| `GET /api/users` returns an empty list or fewer records than requested | `records=0` returns no rows. Otherwise, the limit is only an upper bound and the inner join only includes accounts with matching profiles. Check table counts and earlier generation errors; a schema-only database returns `{"records": []}`. |
| A negative `records` value returns every matching user or post | Expected SQLite behavior on both `/api/users` and `/api/posts`: a negative `LIMIT` is unlimited. Use a positive integer for a bounded response; the application does not enforce a positive range or maximum. |
| `/api/users` still returns only four fields or omits email, birth date, or `user_id` | The current route returns all 16 account/profile fields. Restart the server after updating the source and verify that you are running the current `app.py` and helper; the reloader is disabled. A direct helper call can still intentionally select a subset. |
| `user_country_code`, email, bio, or birth date appears in `/api/users` but not `/api/profile` | Expected: the user endpoint returns account/profile details, while the profile endpoint returns a six-field activity summary. Use `/api/users` or SQLite for those details. |
| Birth components or verification values in `/api/users` are strings | Expected: every user-detail value is converted with `str()`. Verification is `"true"`/`"false"` text, not a JSON boolean; birth components are strings, not JSON numbers. Older integer verification values are returned as `"0"`/`"1"`, not automatically converted. |
| `/api/profile` still returns the old nine-field profile details | Restart the server after updating the source; the reloader is disabled. The current helper returns names, authored posts, reaction/comment counts, and following, not email or birth dates. |
| `/api/users?fields=...` has no effect, even with unsupported names or `fields=,` | Expected: the HTTP route ignores `fields` and always returns all 16 account/profile fields. It does not reject unknown names or return empty objects for comma-only values. |
| A direct `users_route_function()` call returns `Invalid field(s)` | `requested_fields` can contain only names from the [16-field user reference](#get-apiusers--user-details). `user_id`, `user_email`, and `user_birth_date` are valid; `user_city_code`, `user_password_hash`, `row_created_at`, `id`, and `user_age` are not. Names are case-sensitive and are not trimmed or split. Unsupported names return an `ERROR` at step `"3"`; this is not HTTP query-parameter behavior. |
| A direct `users_route_function()` call reports a missing `records_limit` argument | Pass both `dummy_database_file_path` and an integer `records_limit`. Only the HTTP route supplies the default of `10`; the helper has no default. |
| `GET /api/posts` returns HTTP `400` | Supply an integer `records` query parameter or omit it for the default of `10`. Empty, decimal, and non-numeric values return the same invalid-records message as `/api/users`. |
| `GET /api/posts` returns HTTP `500` | Inspect the `Post-Route-Function` component/step and response message. Query errors occur at step `"3"`; verify the database contains `posts` and `profiles`. A missing file can be created empty before the query fails, and integers outside SQLite's supported binding range can also fail. |
| `GET /api/posts` returns only 10 posts, fewer posts than requested, or an empty list | The default is `records=10`; the limit is an upper bound. `records=0` returns no rows, and the inner join omits posts without matching profiles. Empty required tables return `{"records": []}` rather than an error. |
| `/api/posts?fields=post_title` still returns all fields, or the response omits IDs, visibility, and reaction counts | Expected: the post endpoint has no field-selection support and always returns `author`, `post_title`, and `post_body`. Query SQLite directly for additional fields. |
| A direct `post_route_function()` call rejects `dummy_database_file_path` or reports a missing `records_limit` | Its signature is `post_route_function(database_file_path, records_limit)`. Pass the path using `database_file_path` and supply an integer limit; only the HTTP route supplies the default of `10`. |
| `GET /api/profile` returns HTTP `400` | Supply the exact query parameter `userid` with a nonempty value. `user_id` is the Python helper argument, not the HTTP parameter name. Missing or empty values return `Missing userid Parameter; Provide A Valid User Identifier.` |
| `GET /api/profile` returns HTTP `200` with `Unknown` names and no posts | This may mean no joined account/profile matches the ID, or a matching profile has default/fallback names and no authored posts. Check the current `users.user_id` and profile row; IDs change after regeneration. Counts and following are still queried independently and can be nonzero/nonempty for an unprofiled account or orphaned activity. Unmatched IDs do not return HTTP `404`. |
| `GET /api/profile` returns HTTP `500` | Inspect the `Profile-Route-Function` component/step and response message. Step `"3"` queries `users`, `profiles`, and `posts`; step `"4"` queries `likes` and `comments`; step `"5"` queries `follows` and target profiles; step `"6"` builds the response. All six tables must exist. A missing file can be created empty before a query fails. |
| `/api/profile` has no `records` wrapper or ignores `fields`/`records` | Expected: it returns one top-level six-field activity object. Only `userid` affects the summary; authored posts and following have no response limit or field-selection support. |
| `/api/profile` reports more `total_likes` than positive likes on the user's posts | The field counts reactions **made by** the user, including both `Like` and `Dislike`, not positive reactions received by their posts. `total_comments` likewise counts comments made by the user. |
| `/api/profile` lists people under `following`, not the user's followers | Expected: it queries `follower_user_id` for the requested user and returns the followed accounts' title-cased display names, not IDs. |
| A known user has `posts: []` but retains their name | The left join preserves a matching profile with no authored posts. It also skips joined post rows where both title and body are SQL `NULL`; missing required tables still return an error. |
| A direct `profile_route_function()` call rejects `dummy_database_file_path` or `userid` | Its signature is `profile_route_function(database_file_path, user_id)`. Both arguments are required; the HTTP spelling `userid` is not a Python keyword argument. Direct calls return the profile dictionary in `message` and do not log requests. |
| Flask starts despite missing tables or earlier generation errors | `app.py` does not run generation or validate the databases at startup. `/` can work while data routes return HTTP `500` and logging silently fails. Generate and validate the databases separately before serving them. |
| `flask --app app run` cannot find an application | The Flask object is created inside `app.py`'s main block, not at import time. Use `uv run --locked app.py`; no importable WSGI application is currently provided. |
| Server startup reports that port 5000 is in use | Stop the conflicting service, or change the explicit port in `app.py` if needed. The project provides no command-line or environment setting for the server port. |
| `ModuleNotFoundError: No module named 'createrecords'` | Run from the repository root so the namespace package can be imported. The script uses the current working directory for import setup and the database location. |
| API helper imports fail after updating the source, or startup reports `ERROR - [App:S2]` | The five GET helpers are under `apiendpoint/getroute/` and their function names no longer have a `get_` prefix. Use the [current module/function reference](#function-reference), ensure the full nested directory is present, and restart the server; no legacy import aliases or automatic reloader are provided. |
| `--help` or `--dry-run` unexpectedly runs generation or starts Flask | Neither script interprets those flags. On `createdummyrecords.py` they still allow destructive generation; on `app.py` they still start the server. Use the separate-dataset example for a non-destructive trial. |
| `from createdummyrecords import create_dummy_records` raises `ImportError` | The current file is a main-block script, not a module exposing that function. Execute `uv run --locked createdummyrecords.py`, or call the six support functions as in the separate-dataset example. |
| `db_table_create()` reports a missing `log_database_file_path` argument | The initializer now requires both `dummy_database_file_path` and `log_database_file_path`. Create both parent directories before calling it. |
| `server_log` has no new rows despite HTTP responses | The route ignores returned logging errors. Check that the configured log file contains `server_log`, has all current columns (including both header columns and `response_size_in_bytes`), and is writable. Only explicitly handled GET responses are logged successfully; automatic `HEAD` logging violates the method check, while Flask-generated `404`, `405`, and `OPTIONS` responses bypass the handlers. |
| GET requests stop producing log rows after a `HEAD` request or another failed log insert | A failed insert can leave the logger's SQLite connection holding a write lock; later logging errors are silently ignored. See [logging limitations](#retention-and-limitations). Stop and restart the server process to release its connections, and check for other database writers if the lock persists. This does not require destructive regeneration. |
| `write_server_log()` returns `None` | Expected on success. Check for a non-`None` error dictionary rather than reading a success `status` field. |
| A direct `write_server_log()` call reports missing header or size arguments | Pass all nine arguments, including JSON strings for `request_http_headers` and `response_http_headers`, plus `response_size_in_bytes`. The helper has no defaults; use the [direct logging example](#read-only-log-inspection). |
| Logging returns `table server_log has no column named request_http_headers`, `response_http_headers`, or `response_size_in_bytes` | The old log schema has not been migrated. Back up the file and add only the missing columns as described in [log compatibility](#compatibility-with-older-log-databases). Restarting Flask or calling `db_table_create()` does not alter existing tables; destructive regeneration deletes both databases. |
| Logged headers appear as strings rather than dictionaries, or response size differs from character count | Headers are stored as JSON text; decode them with `json.loads()`. Size is the serialized response body's byte length, excluding HTTP headers, not its character count or number of returned records. |
| Direct logging returns `no such table: server_log` | Initialize the log database with `db_table_create(dummy_database_file_path=..., log_database_file_path=...)` first. The logger does not create tables, and a missing file can be created empty before the insert fails. |
| Old request logs disappear | Running `createdummyrecords.py` resets `log/ServerLog.db` along with the dataset. Restarting only `app.py` preserves them; check whether generation was run again or a different working directory selected another file. |
| `comments` is empty | Starting `app.py` does not insert comments. After generation, check `COMMENTS_COUNT` and every stage's console output; with a positive count, a successful full run generates comments. |
| `posts` is empty | Starting `app.py` does not insert posts. After generation, inspect console errors, `USERS_COUNT`, and `POSTS_COUNT`. The generator continues after earlier errors, so its final success line is not proof that posts were inserted. |
| `likes` is empty or contains fewer rows than requested | Zero or negative `LIKES_COUNT` inserts no reactions; positive targets are capped at `USERS_COUNT × POSTS_COUNT`. A successful fresh run with positive user/post counts inserts exactly the capped target. Otherwise, inspect earlier generation errors. |
| Users no longer react to every post | Expected when `LIKES_COUNT` is below the possible pair count. Both the script fallback and `.env.example` set `100000`. Set it to at least `USERS_COUNT × POSTS_COUNT` only if you deliberately need a complete reaction matrix and can support its resource cost. |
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
| An existing `profiles` table lacks `user_birth_date`, `user_country_code`, or `user_city_code`, or profile insertion reports a missing code column | `CREATE TABLE IF NOT EXISTS` does not migrate older tables. Use fresh database paths for a new dataset, or back up and migrate existing data separately. The current user generator inserts both code columns and commits accounts before profile insertion, so a failure can leave unprofiled accounts. |
| Account insertion fails a `user_is_verified` check on an older database | The current schema requires `'true'`/`'false'` text, while older tables may require integers `0`/`1`. The initializer does not alter existing definitions. Use fresh paths for experiments or back up and migrate the schema and stored values; do not run destructive regeneration on data you need to preserve. |
| Generated accounts with `'deleted'` status still have profiles or appear in API responses | Expected: the generator now selects all three account statuses, and status is stored metadata. Neither generation nor the API filters out `'deleted'` or `'suspended'` accounts. |
| All four profile location fields are `'Unknown'` | Country lookup/subdivision generation failed or yielded empty/`'Unknown'` values on all 100 attempts. The generator replaces `user_country`, `user_country_code`, `user_city`, and `user_city_code` together without returning a location-stage error. |
| `user_city` is a state/province/district or does not match `user_country` | Expected: the generator chooses a subdivision from all `pycountry.subdivisions`, independently of the Faker country. The field is not generated with `Faker.city()` and does not guarantee a geographically coherent address. |
| `user_city_code` exists in SQLite but is absent from `/api/users` or rejected by `requested_fields` | Expected: the fixed 16-field user helper does not select or allow this column. HTTP `fields=user_city_code` is ignored. Query `profiles.user_city_code` directly in SQLite. |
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
| `ZoneInfoNotFoundError` for `Asia/Kolkata` | Record generation and request logging both require IANA time-zone data. Install it for the system or supply the Python `tzdata` package. It is not an unconditional project dependency; the lockfile includes it through Faker only on Windows. Missing data can also cause silently ignored logging failures during API requests. |

## Security, performance, and operational considerations

### Security and data handling

- **Development data only:** fictional records and demo password hashes are not a production account system. The account generator's password input is the user ID, not an independently chosen secret.
- **No authentication or authorization:** none of the five Flask endpoints has a login flow, permission layer, or visibility enforcement. `/database` exposes table counts; `/api/users` exposes 16 fields including user IDs, emails, verification/account status, names, usernames, birth-date components and formatted dates, addresses, cities, countries/codes, and bios; `/api/profile` exposes names, all authored posts, counts of reactions/comments made by the user, and followed-user names; and `/api/posts` exposes author names, titles, and bodies regardless of visibility. Both post-returning endpoints can expose private/followers-only posts. Accounts with `'suspended'` or `'deleted'` status are not excluded. No endpoint returns password hashes or record timestamps; restrict access if you point the helpers at non-synthetic data. Fixed response fields, a response limit, or possession of a user ID are not access-control policies.
- **Host information is public to callers:** `/` exposes the server's CPU count, total memory, root-filesystem capacity, and OS platform string without authentication.
- **Request logs can contain credentials:** `ServerLog.db` stores client IP addresses, encoded query parameters, request/response headers, and response-body sizes without encryption, redaction, or per-row expiration. Header snapshots can include authorization tokens and cookies when present; do not send real credentials to this development API. Logs accumulate across server restarts without a retention limit; a successful generator reset removes the entire file. Keep secrets out of URLs, back up logs before regeneration if needed, and apply your own access and retention policy.
- **Development server only:** `app.py` enables Flask debug mode and binds to `0.0.0.0:5000`. Do not expose its debugger or development server to untrusted networks or use this configuration in production.
- **Local storage:** SQLite files and backups are not encrypted by this application. Git ignore rules prevent routine tracking, not local access or accidental disclosure.
- **Declared versus enforced relationships:** enable `PRAGMA foreign_keys = ON` on every relevant connection in any future integration that needs referential integrity. Setting it once in a separate SQLite shell does not change the application's connections.
- **Parameterized record values:** generator inserts use bound parameters for values. Generated text is not HTML sanitization; downstream interfaces must still handle content appropriately.

### Performance and reproducibility

- **Reaction volume is configurable:** for `U` users, `P` posts, and non-negative `L = LIKES_COUNT`, the active reaction generator inserts `min(L, U × P)` rows on a fresh database. Both the example and script fallbacks use 1,000 users and 20,000 posts, allowing 20,000,000 unique pairs, and target 100,000 reactions. Requesting the full matrix still scales multiplicatively.
- **Random pair rejection adds overhead:** reaction generation keeps an in-memory set proportional to the inserted target and retries duplicate samples. The closer the target is to all `N = U × P` possible pairs, the harder it is to sample unseen pairs. Collecting the full matrix takes approximately `N log N` draws in expectation; use a smaller `LIKES_COUNT` to limit density and cost.
- **Argon2 is intentionally resource-intensive:** each generated account hash uses roughly 64 MiB of configured Argon2 working memory, along with the configured time cost and parallelism.
- **Follow attempts are not an exact target:** duplicates consume the attempt budget, and rebuilding the non-self candidate list on each attempt adds work proportional to the user count. Large budgets do not guarantee a complete follow graph.
- **Comments scale with the requested count:** comment generation performs one insert per requested row. Both the script fallback and example request 10,000 comments; an existing `.env` can retain older, larger overrides. It does not deduplicate user–post pairs or guarantee an even distribution across posts.
- **Location generation is bounded but not geographically coherent:** profiles make up to 100 location-generation attempts. Each attempt generates and looks up a country; only a successful lookup proceeds to rebuilding the candidate list from all `pycountry.subdivisions` and sampling a subdivision. No country-based filtering is applied.
- **Explicit garbage collection is post-commit cleanup, not bounded-memory generation:** record generators delete selected ID lists and call `gc.collect()` after insertion. Full candidate lists and pair sets are still held during their loops; reaction memory scales with the target. Cleanup errors can occur after records have committed.
- **Table counts are queried on demand:** `/database` runs six `SELECT COUNT(*)` queries per request, without caching. It does not load full records into the response, but counting large tables still adds database work.
- **System information is collected on demand:** `/` calls `psutil` for CPU, RAM, and root-filesystem totals on each request rather than serving a cached snapshot.
- **Request logging adds synchronous work:** explicitly handled responses serialize both header dictionaries, measure body bytes, and wait for a separate SQLite insert/commit attempt before returning. Header text adds storage per row; log growth is unbounded across server restarts, and the file is removed by a successful generator reset. Returned logging errors, including old-schema insertion failures, are ignored by the application. Failed inserts can retain write locks and cause later logging attempts to wait for SQLite's lock timeout before failing; this is not a durable audit trail.
- **User details have a configurable but uncapped limit:** `/api/users` applies SQL `LIMIT ?` and defaults to 10 rows, then builds the selected response list on each request. There is no maximum limit, offset/page/cursor pagination, or caching. Negative limits fetch all matching rows, and large positive limits can still increase memory usage and response size substantially.
- **HTTP user fields are fixed:** `/api/users?fields=...` is ignored and does not reduce payload or query work. A direct helper call with `requested_fields` selects response keys only after fetching and constructing all 16 detail values; it does not reduce row count or provide database-level column projection.
- **Post details have a configurable but uncapped limit:** `/api/posts` defaults to 10 rows and builds a joined author/title/body list on each request. Negative limits fetch all matching posts, and large positive limits can produce substantial payloads because generated bodies contain several paragraphs. There is no field selection, pagination, explicit ordering, or caching.
- **Profile activity queries on demand:** `/api/profile` uses three separate SQLite connections to fetch names/all authored posts, count reactions/comments by the user, and fetch followed-user names. It builds one six-field object without caching, explicit ordering, pagination, or list limits; `records` and `fields` are ignored. Large post/follow lists and activity-count queries can add substantial work and payload size. The schema has no dedicated index on `likes.user_id` or `comments.user_id`, so these count queries can scan large tables. The queries are not one consistent snapshot, and an unmatched ID still performs all three queries and returns HTTP `200`.
- **No reproducible seed interface:** `secrets`-based identifiers and selections, Faker content, and randomly salted hashes vary between runs. Seeding Faker alone would not make the full dataset deterministic.
- **No coordinated pipeline transaction:** each function manages its own database work, and accounts are committed before profiles. Error paths do not consistently guarantee connection cleanup or transaction rollback; a failed insert can retain a write lock and make subsequent writes report `database is locked`. The code does not provide a pipeline-wide rollback, migration system, or retry policy.
- **Generation reruns are destructive, not incremental:** each `createdummyrecords.py` execution attempts to replace both the dataset and the request-log database, even after a configuration error. Direct account/profile, follow, and reaction calls may leave partial results or fail on existing records; post and comment generation append new rows. Neither mode implements a resumable seeding workflow. Server restarts alone do not regenerate or reset data.

## Development notes

The repository currently contains no automated test suite or configured CI workflow. `createdummyrecords.py` is the standalone generation entry point, and `app.py` independently registers five routes backed by `apiendpoint/getroute/homeroute.py`, `apiendpoint/getroute/databaseroute.py`, `apiendpoint/getroute/usersroute.py`, `apiendpoint/getroute/postroute.py`, and `apiendpoint/getroute/profileroute.py`, with request logging through `log/writeserverlog.py`.

For a manual smoke test that preserves both existing application databases, use the [separate-dataset example](#alternative-generate-a-separate-dataset-programmatically), then run the read-only count, integrity, foreign-key, and query checks against its sample path. You can also call `database_route_function(dummy_database_file_path=...)` and `users_route_function(dummy_database_file_path=..., records_limit=10)` with that sample path to check the API helpers without starting the application. The former returns counts; the latter returns a limited detail list with all 16 string-valued fields by default. Add `requested_fields=["user_first_name", "user_country_code"]` to check a subset, `requested_fields=[]` for empty objects, `requested_fields=["user_id", "user_birth_date"]` for IDs and formatted dates, or `requested_fields=["user_password_hash"]` for a field-validation error at step `"3"`. Over HTTP, check that `/api/users?fields=user_first_name` still returns all 16 fields.

Use `PRAGMA table_xinfo(profiles)` and the [account/profile query](#queries-for-the-current-schema) to inspect both stored generated columns, the `'Unknown'` text defaults, and generated country/subdivision codes. Inspect `PRAGMA table_info(users)` to confirm `user_is_verified` is `TEXT` with default `'false'`, and query its values to check that generated accounts use `'true'`/`'false'`. The account generator can select `'active'`, `'suspended'`, and `'deleted'`; a small random sample need not contain all three. Check that successful location generation has a country alpha-3 code and subdivision name/code, and that exhausting all 100 attempts stores `'Unknown'` in all four location fields. Do not require the subdivision to belong to the generated country: the current code samples them independently. `requested_fields=["user_country_code"]` succeeds and returns only that field in a direct user-helper call, whereas `requested_fields=["user_city_code"]` returns an error at step `"3"`; adding database columns does not automatically expand the API field list. Schema defaults apply when a column is omitted, not when an explicit empty string or SQL `NULL` is supplied; generator/API fallbacks are separate behavior.

Call `post_route_function(database_file_path="database/sample_social_media.db", records_limit=10)` to check posts without starting the application. The sample has 3 posts, so a successful call returns 3 dictionaries containing `author`, `post_title`, and `post_body`. Try `records_limit=0` for an empty list or `records_limit=-1` for all matching posts; this helper has no field-selection argument.

Call `profile_route_function(database_file_path="database/sample_social_media.db", user_id=...)` with a user ID obtained from the sample database to check its six-field activity dictionary in `message`, not a list. Compare `posts` with that user's authored posts, `total_likes` with all their reaction rows including dislikes, `total_comments` with comments they made, and `following` with names reached through their `follower_user_id` rows. A user with no posts should retain their name and return `posts: []`. Try a known-unmatched ID or an empty string to check `Unknown` names, empty lists, and zero counts in a consistent generated dataset; the HTTP route alone rejects missing/empty `userid`. For HTTP checks after application startup, verify matching and unmatched responses, missing/empty `userid` returning `400`, ignored `fields`/`records`, no list truncation, and a corresponding request-log row for each handled GET. Use current IDs from the application database rather than IDs from the separate sample.

Call `home_route_function()` directly to verify the welcome message and `system_info` without generating data. To test logging, use the [direct logging example](#read-only-log-inspection) with `log/sample_server_log.db`, supply both serialized header dictionaries and the body byte count, check that it returns `None`, and inspect that sample file with the read-only log query. Confirm the three new columns with `PRAGMA table_info(server_log)`, decode the header text with `json.loads()`, and compare the stored size to `len(response_body)`. For HTTP checks, verify that logged request headers include an illustrative custom header and that logged response size matches the response body's bytes for successful and handled error responses. Direct API helper calls do not log requests; logging is performed by `app.py`'s route handlers.

Known implementation limitations include:

- No application-level foreign-key enabling, generation-count range validation, positive/maximum API record-limit validation, reset confirmation, pipeline-wide transaction, or resumable generation.
- Follow counts are attempt-based rather than guaranteed totals. Reactions have a configurable total target, capped at the possible user–post pairs, but no per-user/per-post quotas or visibility-aware sampling.
- Profile `user_city`/`user_city_code` values are subdivision names/codes, sampled independently of the country, not a city directory or a guarantee of address consistency. `user_city_code` is stored but not exposed by the fixed API field lists.
- No threaded comments, visibility-aware sampling, general-purpose export helper, or dedicated follow/reaction/comment HTTP endpoints. `/api/users` provides a configurable result limit and 16 fixed string-valued account/profile fields; `/api/posts` provides a configurable limit and three fixed post-detail fields. Neither list endpoint provides HTTP field selection, row filtering, pagination, explicit ordering, or ID lookup; `/api/profile` provides a six-field user activity summary with uncapped authored-post/following lists and counts of reactions/comments made by the user, and `/database` provides counts only. The user helper supports direct-call selection from its 16 fields and rejects unknown names before querying. Profile lookup validates only nonemptiness, ignores `fields`/`records`, and returns HTTP `200` with `Unknown` names and no posts for unmatched profiles instead of `404`; activity counts and following are independently queried.
- No importable full-pipeline function, Flask application factory/WSGI object, or production-server configuration. The generator continues after errors and prints a final success line unconditionally; the server performs no startup database validation. Neither script provides a pipeline rollback or restores deleted databases.
- No automatic database-directory creation. Both file paths are required by the schema initializer, and the standalone generator attempts both resets before log-schema creation, so a log setup failure does not preserve the old dataset or logs.
- No request-log rotation, redaction, complete access logging, or handling of returned logging errors in the routes. Host system information is exposed without authentication.

The examples in this README do not change those behaviors; they show how to use and inspect the existing implementation.

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the complete terms.

The MIT License permits use, copying, modification, merging, publication, distribution, sublicensing, and sale of the software, provided that the copyright and permission notices are retained in copies or substantial portions of the software.

The software is provided **"AS IS"**, without warranty of any kind. Refer to the license file for the full warranty disclaimer and limitation of liability.

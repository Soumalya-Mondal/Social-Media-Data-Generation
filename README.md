# Social Media Data Generation

**A Python, SQLite, and Flask toolkit for generating synthetic social-media datasets and querying them as JSON.**

The project generates fictional accounts, profiles, directed follows, posts, comments, and positive/negative reactions to both posts and comments in SQLite. A standalone generator prepares the databases, and a separate Flask application serves eight GET endpoints: a welcome message, host health information, dashboard statistics, database-wide user details, compact and full user profiles, posts by a user, and individual posts with comments and reaction counts. Requests handled by the application are logged to a second SQLite database.

**Project version:** `0.1.0` · **Python requirement:** `>=3.15` · **Storage:** SQLite · **Dependency management:** uv · **License:** [MIT](LICENSE)

> [!NOTE]
> **Project closed — final documentation.** Active development has ended. This README is the final reference for the implementation retained in this repository; no further features, bug fixes, dependency updates, or support are planned. The code remains available as-is for learning and local experimentation under the MIT License. See [Project status and scope](#project-status-and-scope) before reusing it.

> [!IMPORTANT]
> Generation and serving are separate operations. To create a new dataset, install dependencies, configure `.env`, prepare storage and backups, run `uv run --locked createdummyrecords.py`, inspect all generation output, and validate the databases before starting `uv run --locked app.py`. To keep the database snapshots already tracked in this repository, skip generation, validate the existing files, and start the server. Run commands from the repository root. The server does not generate records, initialize tables, or reset either database, but handled requests append logs.

> [!WARNING]
> **Every execution of `createdummyrecords.py` attempts to delete and recreate both `database/DummySocialMedia.db` and `log/ServerLog.db`.** Stop database users and back up data and logs you need before generation. The script continues after errors and prints its final success line unconditionally—even invalid configuration does not prevent the reset stage. There is no reset confirmation, help mode, or dry-run mode.

## Contents

- [Project status and scope](#project-status-and-scope)
- [Overview](#overview)
- [Architecture and repository structure](#architecture-and-repository-structure)
- [Requirements and technology stack](#requirements-and-technology-stack)
- [Installation and quick start](#installation-and-quick-start)
- [Configuration](#configuration)
- [HTTP endpoints](#http-endpoints)
  - [Database-wide user details](#database-wide-user-details)
  - [Full-profile lookup](#full-profile-lookup)
- [Request logging](#request-logging)
- [Database schema](#database-schema)
- [Data-generation modules](#data-generation-modules)
- [Response contract and error handling](#response-contract-and-error-handling)
- [Inspecting and validating the databases](#inspecting-and-validating-the-databases)
- [Troubleshooting](#troubleshooting)
- [Security, performance, and operational considerations](#security-performance-and-operational-considerations)
- [API load-testing reference](#api-load-testing-reference)
- [Manual verification reference](#manual-verification-reference)
- [License](#license)

## Project status and scope

**Status: closed / no longer actively maintained.** Version `0.1.0` is the version declared in `pyproject.toml`; this documentation update does not create a new release or change the code. This notice describes the project's maintenance status, not whether the hosting platform has marked the repository read-only.

The retained scope is synthetic-data generation, SQLite schema initialization, read-only-style JSON queries through Flask, and request logging. It is **not** a deployable social network, a production API, a real-account authentication system, or a maintained service. There is no web interface, write API, migration framework, automated unit/integration test suite, or configured CI workflow. An optional [k6 load-testing script and historical report](#api-load-testing-reference) are retained, but they do not comprehensively verify API correctness.

The remaining sections document how the final code actually behaves, including destructive resets, incomplete error handling, unrestricted data exposure, and performance limits. Those limitations remain in the code; they are not a roadmap or promises of future work. If you reuse or fork the project, you are responsible for reviewing security, dependencies, compatibility, and data handling. Thank you to everyone who explored or contributed to the project.

## Overview

The codebase has four responsibilities:

1. **Schema initialization:** create seven social-media tables and a separate `server_log` table.
2. **Synthetic generation:** populate accounts/profiles, follows, posts with authors and visibility, post reactions, comments with IDs, and comment reactions.
3. **HTTP responses:** query existing data and host information through eight GET routes.
4. **Request logging:** store request metadata, serialized headers, response status, and response-body byte counts.

### Current HTTP interface

| Method | Path | Successful response body |
| --- | --- | --- |
| `GET` | `/` | `{"message": "Welcome To Social Media Data Generation API"}` |
| `GET` | `/health` | `{"system_info": {...}}` with host OS, architecture, CPU, memory, and storage information |
| `GET` | `/dashboard` | `{"records": {"user_counts": ..., "post_counts": ..., "country_users": [...]}}` with nested `city_users` per country, including profile counts and `user_names` lists |
| `GET` | `/databasedetails` | `{"records": {"user_details": [...]}}` with a full three-section profile for every account in `users` |
| `GET` | `/api/profile?userid=<user-id>` | `{"user_details": {...}}` with eleven fields: names, bio, location codes, and six activity/follow counts |
| `GET` | `/api/fulluserprofile?userid=<user-id>` | `{"user_details": {"user_profile_details": {...}, "user_follow_details": {...}, "user_posts_details": {...}}}` with account data, follow identities, posts, comments, and reaction identities/counts |
| `GET` | `/api/userposts?userid=<user-id>` | `{"user_post_details": [...]}` with all posts by that user; each five-field record includes title/body and reaction/comment counts |
| `GET` | `/api/post?postid=<post-id>` | `{"post_details": {...}}` with five fields: title/body, separate like/dislike counts, and `post_comments` containing comment reaction counts |

**Final interface:** the route table above is authoritative. `/database`, `/api/fullprofile`, `/api/users`, and `/api/posts` are not registered and return Flask's default HTTP `404`. There are no legacy route or import aliases. No route implements a `records` query limit or field selection. Generation reads `POST_LIKES_COUNT` and `COMMENT_LIKES_COUNT`; the older `LIKES_COUNT` setting is ignored. See the endpoint sections for exact response shapes.

**Full user profiles:** `/api/fulluserprofile` is a separate endpoint, not an alias or replacement for `/api/profile`. Both use `userid` and wrap their results in `user_details`, but full-profile responses contain three nested sections rather than the compact eleven-field summary. Full profiles expose account email, username, formatted birth date, address, verification as a JSON Boolean, account status, location names/codes, the account's own user ID, and followed/following/reacting-user IDs and display names. They also include post visibility and nested comment reactions. `/databasedetails` provides the same per-user shape for every account under `records.user_details`. See [Full-profile lookup](#full-profile-lookup) and [Database-wide user details](#database-wide-user-details) for exact keys and limitations.

`/api/profile`, `/api/userposts`, and `/api/post` omit user/post/comment IDs and activity ID lists; `/api/fulluserprofile` and `/databasedetails` are the exceptions for **user IDs**, not post or comment IDs. No endpoint returns post IDs, comment IDs, password hashes, or row timestamps. Obtain user IDs from `records.user_details[].user_profile_details.user_id` on `/databasedetails` for accounts with matching profiles, or use SQLite for a smaller lookup. Post IDs require SQLite. `/api/profile` exposes location codes as `country_code`/`city_code`; full profiles retain `user_country_code`/`user_city_code` and add their names; `/dashboard` includes both codes and title-cased first/last display names in its nested location grouping, but no user IDs or generated usernames.

### Generation pipeline

`createdummyrecords.py` attempts these stages in order. A returned `ERROR` or caught exception is printed but does not stop subsequent stages.

| Stage | Function | Behavior |
| --- | --- | --- |
| 1. Initialize schemas | `db_table_create()` | Create `server_log`, then `users`, `profiles`, `follows`, `posts`, `likes`, `comments`, and `comment_likes` |
| 2. Accounts and profiles | `users_generator()` | Insert credentials, then profiles for all account IDs; SQLite derives usernames and formatted birth dates |
| 3. Follows | `followers_generation()` | Attempt random directed pairs; skip self-follows and duplicate samples within the call |
| 4. Posts | `posts_generator()` | Insert titles, multi-paragraph bodies, authors in `posts.user_id`, visibility, and timestamps |
| 5. Post reactions | `post_likes()` | On a fresh table, insert up to the capped target of unique user–post pairs; each is a `Like` or `Dislike` |
| 6. Comments | `comments_generator()` | Generate unique comment IDs and independently sampled user–post comments; repeated pairs are allowed |
| 7. Comment reactions | `comment_likes_generator()` | On a fresh table, insert up to the capped target of unique user–comment pairs; each is a `Like` or `Dislike` |

With positive user/post/comment counts, non-negative remaining counts, and a successful fresh run:

| Table | Expected row count |
| --- | --- |
| `users` | `USERS_COUNT` |
| `profiles` | `USERS_COUNT` |
| `follows` | Actual unique samples; at most `min(FOLLOWERS_COUNT, USERS_COUNT × (USERS_COUNT - 1))` |
| `posts` | `POSTS_COUNT` |
| `likes` | `min(POST_LIKES_COUNT, USERS_COUNT × POSTS_COUNT)` |
| `comments` | `COMMENTS_COUNT` |
| `comment_likes` | `min(COMMENT_LIKES_COUNT, USERS_COUNT × COMMENTS_COUNT)` |

Generation initializes but does not populate `server_log`; handled application requests append logs afterward.

## Architecture and repository structure

### Execution flow

```mermaid
flowchart TD
    A[Run createdummyrecords.py from repository root] --> B[Resolve paths, load .env, parse counts]
    B --> C[Attempt deletion of both database files]
    C --> D[Create log schema and seven social-media tables]
    D --> E[Generate accounts and profiles]
    E --> F[Generate follows]
    F --> G[Generate posts]
    G --> H[Generate post reactions]
    H --> I[Generate comments with unique IDs]
    I --> N[Generate comment reactions]
    N --> J[Print unconditional final success line and exit]
    J -. Inspect all output and validate databases .-> K[Separately run app.py]
    K --> L[Serve eight GET routes including database-wide and full user details]
    L --> M[Attempt synchronous request logging]
```

This shows the intended workflow, not a guarantee of success. There is no pipeline-wide transaction or rollback. Schema creation commits separately for each table, accounts commit before profiles, and later failures do not undo earlier committed stages. The final `SUCCESS - Dummy Records Created Successfully` line or a normal exit alone does **not** prove that generation succeeded.

Both executable scripts resolve database paths from the **current working directory**, not their file locations. Neither script nor the schema initializer creates parent directories. A log-schema failure after a successful reset can leave both previous files deleted. The server performs no startup database validation: `/` and `/health` can work while data routes fail and logging errors are silently ignored.

### Repository layout

```text
Social-Media-Data-Generation/
├── app.py                          # Serve existing data through eight GET routes
├── apiendpoint/
│   ├── homeroute.py                 # Welcome message for GET /
│   ├── healthroute.py               # Host information for GET /health
│   ├── dashboardroute.py            # Account/post totals and location counts/display-name lists
│   ├── databasedetailsroute.py      # Full user details for every account
│   ├── profileroute.py              # Names, bio, location codes, and activity/follow counts
│   ├── fulluserprofileroute.py      # Account/follow details and nested posts/comments/reactions
│   ├── userpostsroute.py            # User's post titles/bodies with reaction/comment counts
│   └── postroute.py                 # One post with comments and post/comment reaction counts
├── SampleAPIResponse/              # Saved illustrative JSON responses for all eight routes
│   ├── home.json
│   ├── health.json
│   ├── dashboard.json
│   ├── profile.json
│   ├── databasedetails.json
│   ├── fulluserprofile.json
│   ├── userposts.json
│   └── post.json
├── ServerAPITesting/
│   ├── ServerAPITesting.js          # Optional k6 HTTP load test with hard-coded IDs
│   └── APITestResult.txt            # Historical report, not a current performance guarantee
├── createdummyrecords.py           # Destructive reset and generation entry point
├── createrecords/
│   ├── dbtablecreate.py             # Social-media and request-log schemas
│   ├── usersgenerator.py            # Accounts and profiles
│   ├── followersgeneration.py       # Directed follow pairs
│   ├── postsgenerator.py            # Posts, authorship, and visibility
│   ├── postlikes.py                 # Unique Like/Dislike post reactions
│   ├── commentsgenerator.py         # Randomly assigned comments with unique IDs
│   └── commentlikesgeneration.py    # Unique Like/Dislike comment reactions
├── database/
│   └── DummySocialMedia.db          # Tracked dataset snapshot; replaced by generation
├── log/
│   ├── writeserverlog.py            # Request-log insertion helper
│   └── ServerLog.db                 # Tracked log snapshot; appended by handled requests
├── .env.example                    # Example generation counts
├── .gitignore
├── .python-version                 # Selects Python 3.15
├── pyproject.toml
├── uv.lock
├── LICENSE
└── README.md
```

Both `database/DummySocialMedia.db` and `log/ServerLog.db` are **already tracked in Git** as generated snapshots. They may be inspected and used without regeneration after validating their schemas and integrity. They are not immutable fixtures: generation attempts to replace both, and handled server requests modify the log snapshot. Create `database/` if absent before generation; `log/` also contains tracked source code and must not be removed.

`.env`, `.venv/`, and Python bytecode are ignored by Git. The current `.gitignore` does **not** ignore database files or the `database/` directory: changes to the tracked snapshots, additional generated datasets, request logs, and database backups can appear in `git status` and be staged. Review them before committing; logs may contain sensitive request metadata. Saved JSON responses and the load-test report are illustrative/historical artifacts, not outputs automatically refreshed by either Python entry point.

The support directories have no `__init__.py` files and are imported as namespace packages when the repository root is on `sys.path`. Both executable scripts append the current working directory to `sys.path`; run the documented commands from the repository root. Custom database paths do not locate the project's source modules for you.

### Function reference

| Module | Function signature | Responsibility |
| --- | --- | --- |
| `createrecords.dbtablecreate` | `db_table_create(dummy_database_file_path: str, log_database_file_path: str)` | Initialize both schemas without deleting files or creating directories |
| `createrecords.usersgenerator` | `users_generator(dummy_database_file_path: str, user_count: int)` | Insert accounts, then profiles for all account IDs |
| `createrecords.followersgeneration` | `followers_generation(dummy_database_file_path: str, followers_count: int)` | Attempt random non-self follow pairs |
| `createrecords.postsgenerator` | `posts_generator(dummy_database_file_path: str, post_count: int)` | Insert posts with authors and visibility |
| `createrecords.postlikes` | `post_likes(dummy_database_file_path: str, post_likes_count: int)` | Insert a capped target of new unique post reactions |
| `createrecords.commentsgenerator` | `comments_generator(dummy_database_file_path: str, comment_count: int)` | Insert randomly assigned comments with unique IDs |
| `createrecords.commentlikesgeneration` | `comment_likes_generator(database_file_path: str, comment_likes_count: int)` | Insert a capped target of new unique comment reactions |
| `apiendpoint.homeroute` | `home_route_function()` | Return the welcome message and internal metadata |
| `apiendpoint.healthroute` | `health_route_function()` | Return a host-information dictionary in `message` |
| `apiendpoint.dashboardroute` | `dashboard_route_function(dummy_database_file_path: str)` | Return account/post totals and nested country/subdivision profile counts and display-name lists |
| `apiendpoint.databasedetailsroute` | `database_details_route_function(database_file_path: str)` | Return full user details for every account under helper `message["records"]["user_details"]` |
| `apiendpoint.profileroute` | `profile_route_function(database_file_path: str, user_id: str)` | Return eleven profile fields with bio and activity/follow counts |
| `apiendpoint.fulluserprofileroute` | `full_user_profile_route_function(database_file_path: str, user_id: str)` | Return nested account, follow, and authored-post details with comments and reaction identities/counts |
| `apiendpoint.userpostsroute` | `user_posts_route_function(database_file_path: str, user_id: str)` | Return all posts by the user under helper `records`, with five fields per post |
| `apiendpoint.postroute` | `post_route_function(database_file_path: str, post_id: str)` | Return five post fields with comments and post/comment reaction counts |
| `log.writeserverlog` | `write_server_log(log_database_file_path: str, request_method: str, request_http_headers: str, request_path: str, request_parameter: str, response_status_code: int, response_http_headers: str, response_size_in_bytes: int, client_ip: str)` | Append a request log; all nine arguments are required |

Schema/generator functions return four-field `dict[str, str]` results. API helpers return the same metadata keys, with a string or dictionary in a successful `message`; the user-posts helper's dictionary contains a `records` list, while the database-details helper contains a `records` object holding `user_details`. The logger returns `None` on success or an error dictionary on failure. See [Response contract](#response-contract-and-error-handling).

Executing any of the 16 support modules directly only defines its function. `createdummyrecords.py` and `app.py` run their workflows only inside `if __name__ == '__main__'`. There is no importable `create_dummy_records()` pipeline function. The Flask object and routes are also created inside the main block, so `app.py` is not an importable Flask CLI/WSGI application or application factory.

## Requirements and technology stack

### Runtime requirements

- **Python 3.15 or newer**, as declared in `pyproject.toml`; `.python-version` selects `3.15`.
- **uv** for the recommended dependency workflow.
- Python's standard-library **SQLite support**, linked against SQLite **3.31.0 or newer** for stored generated columns.
- Existing parent directories and write permissions for both database files.
- IANA time-zone data for **`Asia/Kolkata`** during generation and request logging. Install system time-zone data or provide Python's `tzdata` package if necessary. The lockfile includes `tzdata` only as a Windows-specific transitive dependency of Faker, not an unconditional project dependency.

**Optional tooling:** `curl` for the HTTP examples, the SQLite CLI for interactive inspection, and [Grafana k6](https://grafana.com/docs/k6/latest/set-up/install-k6/) for the retained load test. k6 is a separate executable, not a Python dependency or a Node.js script; `uv sync` does not install it.

No separate database server is required. The SQLite command-line tool is optional. Host health reporting depends on the platform and permissions available to `psutil`; the code does not query temperature sensors.

### Direct dependencies

| Dependency | Declared requirement | Version in `uv.lock` | Role |
| --- | --- | --- | --- |
| `argon2-cffi` | `>=25.1.0` | `25.1.0` | Account password hashing |
| `faker` | `>=40.69.0` | `40.83.0` | Fictional identity and text generation |
| `flask` | `>=3.1.3` | `3.1.3` | Development HTTP server and JSON serialization |
| `psutil` | `>=7.2.2` | `7.2.2` | Logical CPU count, memory, and root-filesystem information for `/health` |
| `pycountry` | `>=26.2.16` | `26.2.16` | Country lookup and subdivision name/code sampling |
| `python-dotenv` | `>=1.2.4` | `1.2.4` | Explicit generation configuration loading and Flask's automatic dotenv loading |

Standard-library modules supply filesystem access, SQLite connections, cryptographically strong selections, timestamps, and time-zone conversion.

## Installation and quick start

Run commands from the repository root. The full sequence below creates a **new** dataset. To retain the tracked database snapshots, complete dependency installation, run [read-only validation](#read-only-count-and-integrity-checks), and go directly to [Start the API](#5-start-the-api); `.env` generation counts are not needed for serving existing data. Do not run the generator merely to start or test the API.

### 1. Install dependencies

With uv installed:

```bash
uv sync --locked
```

If the selected interpreter is unavailable, install it first and rerun synchronization:

```bash
uv python install 3.15
uv sync --locked
```

`--locked` requires consistency between the lockfile and project metadata instead of silently updating the lockfile. Check the selected interpreter, SQLite, and time-zone data with:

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

### 2. Configure generation

**Only if `.env` does not already exist**, copy the example:

```bash
cp .env.example .env
```

The example and all six script fallbacks use:

```dotenv
USERS_COUNT=100
FOLLOWERS_COUNT=50
POSTS_COUNT=2000
POST_LIKES_COUNT=1000
COMMENTS_COUNT=1000
COMMENT_LIKES_COUNT=1000
```

Spaces around `=` in `.env.example` are accepted by `python-dotenv`. Existing process environment variables override `.env`; existing `.env` values are not rewritten when defaults change. A missing `.env` still selects these fallbacks unless process values override them—it does **not** select a smaller trial dataset.

`FOLLOWERS_COUNT` is a total attempt budget, not a guaranteed row count or followers per user. `POST_LIKES_COUNT` and `COMMENT_LIKES_COUNT` each combine `Like`/`Dislike` reactions, capped at the possible user–post and user–comment pairs respectively on a fresh table. The example requests 1,000 post reactions out of 200,000 possible pairs and 1,000 comment reactions out of 100,000 possible pairs, not complete reaction matrices. Rename an older `.env`'s `LIKES_COUNT` to `POST_LIKES_COUNT` and add `COMMENT_LIKES_COUNT`; the old name is not read. See [Configuration](#configuration) for prerequisites and validation limitations.

The example includes 100 Argon2 hashes, 2,000 multi-paragraph posts, 1,000 comments, and 1,000 reactions each to posts and comments. Runtime depends on your machine; use the [smaller trial](#optional-smaller-trial-dataset) or [separate programmatic dataset](#alternative-separate-programmatic-dataset) for a lighter first experiment. Increasing counts also increases generation cost and uncapped API payloads.

### 3. Prepare storage and backups

```bash
mkdir -p database log
```

SQLite creates database files, not parent directories. Do not remove `log/`: it contains the logging source module.

If either database exists and must be preserved, stop Flask and other database users and copy the applicable files to **unused backup filenames** before generation:

```bash
cp database/DummySocialMedia.db database/DummySocialMedia.backup.db
cp log/ServerLog.db log/ServerLog.backup.db
```

Skip a copy command if its source does not exist; do not overwrite a backup you need. These `*.db` backups are **not ignored by the current `.gitignore`**. Store private backups outside the repository or ensure they are not staged.

### 4. Generate and validate

> **Destructive:** the following command attempts to replace both application databases.

```bash
uv run --locked createdummyrecords.py
```

Alternatively, `uv run --locked python -m createdummyrecords` performs the same reset/generation sequence. Both exit without starting Flask. Do not generate while another process is using either database.

With the example counts, a successful fresh run prints:

```text
SUCCESS - Tables Created Successfully
SUCCESS - 100 User(s) Generated And Inserted Successfully
SUCCESS - 100 Profile(s) Generated And Inserted Successfully
SUCCESS - <actual-follow-count> Follower(s) Generated And Inserted Successfully
SUCCESS - 2000 Post(s) Generated And Inserted Successfully
SUCCESS - 1000 Post Like(s) Generated And Inserted Successfully
SUCCESS - 1000 Comment(s) Generated And Inserted Successfully
SUCCESS - 1000 Comment Like(s) Generated And Inserted Successfully
SUCCESS - Dummy Records Created Successfully
```

`<actual-follow-count>` varies and is at most 50; duplicate samples are skipped without retries. The account success line is printed before profiles are generated, so it does not prove profile success. Both `Post Like(s)` and `Comment Like(s)` include positive and negative reactions. When existing files are removed, their removal messages precede schema creation:

```text
SUCCESS - Existing Database File Removed: "DummySocialMedia.db"
SUCCESS - Existing Log Database File Removed: "ServerLog.db"
```

Read the **entire** output and run [read-only validation](#read-only-count-and-integrity-checks) before serving. A final success line or normal exit is not a reliable failure signal, and failed resets can leave old files in place.

> [!CAUTION]
> Neither executable script has an argument parser. Passing `--help` or `--dry-run` to `createdummyrecords.py` still runs destructive generation; passing them to `app.py` still starts the server. Configure counts through `.env`/environment variables, or use support functions for custom paths.

### 5. Start the API

```bash
uv run --locked app.py
```

Alternatively, run `uv run --locked python -m app`. The server binds to **`0.0.0.0:5000`**, enables debug mode, and disables the automatic reloader. For local requests, use `http://127.0.0.1:5000/`. Keep this development server restricted to a trusted environment; it is not a production deployment.

From another terminal:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/dashboard
curl http://127.0.0.1:5000/databasedetails
curl 'http://127.0.0.1:5000/api/profile?userid=AbCdEf123456GhIj'
curl 'http://127.0.0.1:5000/api/fulluserprofile?userid=AbCdEf123456GhIj'
curl 'http://127.0.0.1:5000/api/userposts?userid=AbCdEf123456GhIj'
curl 'http://127.0.0.1:5000/api/post?postid=MnOpQr789012StUv'
```

Replace the illustrative IDs with IDs from the current database using [Obtain a user ID](#obtain-a-user-id) and [Obtain a post ID](#obtain-a-post-id). `/api/userposts` does not return post IDs. Each explicitly handled GET attempts to append a request log. Press **Ctrl+C** to stop the server. Server restarts preserve both databases and append to existing logs; changing generation counts on the server command has no effect.

### Optional: smaller trial dataset

On a POSIX shell, override all six counts for one generator run without editing `.env`:

```bash
USERS_COUNT=5 FOLLOWERS_COUNT=6 POSTS_COUNT=3 POST_LIKES_COUNT=10 COMMENTS_COUNT=8 COMMENT_LIKES_COUNT=12 uv run --locked createdummyrecords.py
```

A successful run produces 5 accounts, 5 profiles, up to 6 follows, 3 posts, 10 post reactions, 8 comments, and 12 comment reactions. Validate, then start `app.py` separately.

> [!WARNING]
> Smaller counts do not make this a dry run: it still attempts to replace **both** application databases. To preserve them, use separate paths below.

### Alternative: separate programmatic dataset

This complete POSIX-shell command uses the support functions to generate a small dataset in `database/sample_social_media.db` and initialize `log/sample_server_log.db`, preserving the fixed application files. It creates parent directories, refuses to reuse either sample file, and raises on the first failed stage:

```bash
uv run --locked python - <<'PY'
from pathlib import Path

from createrecords.commentlikesgeneration import comment_likes_generator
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
    (post_likes, {"post_likes_count": 10}),
    (comments_generator, {"comment_count": 8}),
)

for generator, options in stages:
    result = generator(dummy_database_file_path=str(database_path), **options)
    print(f'{result["status"]} - {result["message"]}')
    if result["status"] != "SUCCESS":
        raise RuntimeError(result)

# This helper uses database_file_path, unlike the preceding generators.
result = comment_likes_generator(
    database_file_path=str(database_path), comment_likes_count=12,
)
print(f'{result["status"]} - {result["message"]}')
if result["status"] != "SUCCESS":
    raise RuntimeError(result)

print(f"Dataset saved to: {database_path.resolve()}")
print(f"Log schema saved to: {log_database_path.resolve()}")
PY
```

On another shell, save the Python code between the `PY` markers to a file in the repository root and run it with `uv run --locked <filename>.py`. A failed stage may leave partial sample files; the example does not start Flask. The log table stays empty unless you explicitly write to it. To inspect this dataset, substitute the sample filenames into the inspection commands.

Support calls do not reset files or read `.env`. Initialize schema first, generate accounts/profiles before posts, generate posts before post reactions/comments, and generate comments before comment reactions; follows need accounts only. `app.py` still uses its fixed application paths, not these sample paths. You can call API helpers directly with the sample database.

### Alternative: schema only

Calling the initializer does not delete files or generate records:

```python
from pathlib import Path
from createrecords.dbtablecreate import db_table_create

database_path = Path("database/schema_preview.db")
log_database_path = Path("log/schema_preview_log.db")
for path in (database_path, log_database_path):
    path.parent.mkdir(parents=True, exist_ok=True)

result = db_table_create(
    dummy_database_file_path=str(database_path),
    log_database_file_path=str(log_database_path),
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result)
```

Use distinct files for the two schemas. `CREATE TABLE IF NOT EXISTS` preserves existing tables but **does not migrate or validate them**. Old profiles may lack generated birth dates and location-code columns; old account verification constraints may require integers rather than current `'true'`/`'false'` text. Old `comments` tables may lack `comment_id`; creating `comment_likes` does not add or backfill that column. Choose fresh paths for experiments or back up and perform an explicit migration. Running the standalone generator recreates schemas by deletion, not migration; starting the server does neither.

## Configuration

`createdummyrecords.py` explicitly loads `<current-working-directory>/.env` and is the only entry point that parses and uses the six generation counts. `app.py` does not read or use those counts. However, its `Flask.run()` call leaves Flask's default dotenv loading enabled: with `python-dotenv` installed, the development runner can automatically load discovered `.env` and `.flaskenv` files into the process environment. This does not generate records or override the explicit host, port, and debug arguments in `app.py`.

| Variable | Script fallback | `.env.example` | Effect |
| --- | --- | --- | --- |
| `USERS_COUNT` | `100` | `100` | New accounts; profiles are then generated for all account IDs |
| `FOLLOWERS_COUNT` | `50` | `50` | Random follow-pair attempts |
| `POSTS_COUNT` | `2000` | `2000` | New post records |
| `POST_LIKES_COUNT` | `1000` | `1000` | New positive/negative post reactions, capped at users × posts on a fresh run |
| `COMMENTS_COUNT` | `1000` | `1000` | New comment records |
| `COMMENT_LIKES_COUNT` | `1000` | `1000` | New positive/negative comment reactions, capped at users × comments on a fresh run |

All counts use `int(...)`, parsed sequentially in one `try` block: users, follows, posts, comments, post reactions, then comment reactions. Invalid integers print `ERROR - [Create-Dummy-Records:S4]`, but the script **continues to deletion and generation**. Previously assigned counts may remain usable; unassigned counts produce later errors. Existing process values take precedence over `.env` under the default `load_dotenv()` behavior, and missing values independently use their fallbacks. `LIKES_COUNT` is ignored; it is not a fallback alias for `POST_LIKES_COUNT`.

No range validation is implemented. For an error-free full pipeline, use **`USERS_COUNT > 0`, `POSTS_COUNT > 0`, `COMMENTS_COUNT > 0`**, and non-negative follow/post-reaction/comment-reaction counts. One user produces no follows. Zero or negative user/post counts are not a supported schema-only mode: posts require existing users even for a zero target, and post reactions/comments require existing users and posts even for zero targets. Comment reactions require existing comments and users **even when `COMMENT_LIKES_COUNT=0`**; setting `COMMENTS_COUNT=0` therefore makes the final generation stage return an error. Negative follow/reaction targets make no insert attempts when prerequisites are met. Use the initializer directly for schema-only work.

### Other settings defined in code

| Setting | Current behavior |
| --- | --- |
| Dataset path | `<current-working-directory>/database/DummySocialMedia.db` in both executable scripts |
| Log path | `<current-working-directory>/log/ServerLog.db` in both scripts |
| Reset | Generator attempts both deletions every run; server never resets files |
| Host and port | `0.0.0.0:5000` |
| Debug/reloader | `debug=True`, `use_reloader=False` |
| Dashboard locations | Country/subdivision profile counts and title-cased `user_names` lists; no user IDs, filters, or result limit |
| User-posts list | All posts matching `userid`; no limit, pagination, or explicit ordering |
| Profile/full-profile/user-posts parameter | Exactly `userid`; required and nonempty, but not trimmed or format-validated |
| Single-post parameter | Exactly `postid`; required and nonempty, but not trimmed or format-validated |
| Profile fields | Five strings and six integer counts inside `user_details`; no ID lists or field selection |
| Full-profile fields | Three sections inside `user_details`: account/profile data, follow counts/identities, and all authored posts with visibility, comments, and reaction counts/identities; no post/comment IDs or timestamps |
| Database-wide details | All account IDs from `users`, expanded into full-profile objects under `records.user_details`; no parameters, filters, pagination, or result limit |
| User-post fields | Two strings and three integer counts per entry in `user_post_details`; no IDs or field selection |
| Single-post fields | Two strings, two integer counts, and `post_comments` inside `post_details`; no author, IDs, visibility, or timestamps |
| Timestamp zone | `Asia/Kolkata`; ISO 8601 text with `+05:30` offset |
| User/post/comment IDs | 16 characters sampled from ASCII letters and digits |
| Birth-year generation | Hard-coded range `1900`–`2024`, inclusive |
| Account verification | Random `'true'`/`'false'` strings |
| Account status | Random `'active'`, `'suspended'`, or `'deleted'`; no API filtering |
| Location generation | Country alpha-3 lookup plus an independently sampled ISO subdivision name/code; up to 100 attempts, then all four fields become `'Unknown'` |
| Logging | Synchronous insert with unredacted JSON header strings and serialized response-body byte count; no rotation |

There are no project-defined environment variables or CLI options for paths, host, port, time zone, or random seed. Support functions accept explicit paths; the database-details/post/profile/full-profile/user-posts helpers and comment-reaction generator use `database_file_path`, while the dashboard and other generators use `dummy_database_file_path`. The single-post helper requires `post_id`; the profile, full-profile, and user-posts helpers require `user_id`; the database-details helper takes only the path. No route implements the `records` or `fields` query parameters or a configurable result limit; response wrappers and helpers' internal `records` keys are unrelated to query limits.

## HTTP endpoints

Successful responses use HTTP `200`. Helpers do not generate records or validate database integrity. All database-backed helpers use ordinary `sqlite3.connect()` calls, **not read-only mode**: if a file is missing but its parent exists, SQLite can create an empty file before a query fails. Use the read-only inspection commands when you must avoid that side effect.

Saved response examples are available in [SampleAPIResponse/home.json](SampleAPIResponse/home.json), [SampleAPIResponse/health.json](SampleAPIResponse/health.json), [SampleAPIResponse/dashboard.json](SampleAPIResponse/dashboard.json), [SampleAPIResponse/databasedetails.json](SampleAPIResponse/databasedetails.json), [SampleAPIResponse/profile.json](SampleAPIResponse/profile.json), [SampleAPIResponse/fulluserprofile.json](SampleAPIResponse/fulluserprofile.json), [SampleAPIResponse/userposts.json](SampleAPIResponse/userposts.json), and [SampleAPIResponse/post.json](SampleAPIResponse/post.json). They illustrate the current JSON shapes, not fixed values, live health readings, or IDs from your database.

### Welcome

**`GET /`** calls `home_route_function()` and returns:

```json
{
  "message": "Welcome To Social Media Data Generation API"
}
```

The helper has no imports, database query, or system-information collection. Internal `status`, `file_name`, and `step` are not exposed. The route separately attempts request logging.

### Host health information

**`GET /health`** calls `health_route_function()` and exposes its `message` dictionary under `system_info`. An illustrative response is:

```json
{
  "system_info": {
    "os": "Linux-6.12.0-x86_64-with-glibc2.40",
    "architecture": "x86_64",
    "cpu_count": 8,
    "total_memory_in_bytes": 17179869184,
    "used_memory_in_bytes": 8589934592,
    "free_memory_in_bytes": 8589934592,
    "total_storage_in_bytes": 549755813888,
    "used_storage_in_bytes": 274877906944,
    "free_storage_in_bytes": 274877906944
  }
}
```

These nine fields describe the **server host**, not the requesting client or dataset, and are collected on each request.

| Field | JSON type | Source |
| --- | --- | --- |
| `os` | String | `platform.platform()` |
| `architecture` | String | `platform.machine()` |
| `cpu_count` | Integer or `null` | `psutil.cpu_count()`; logical CPU count |
| `total_memory_in_bytes` | Integer | `psutil.virtual_memory().total` |
| `used_memory_in_bytes` | Integer | `psutil.virtual_memory().used` |
| `free_memory_in_bytes` | Integer | Memory `total - used` |
| `total_storage_in_bytes` | Integer | `psutil.disk_usage('/').total` |
| `used_storage_in_bytes` | Integer | Root-filesystem `used` |
| `free_storage_in_bytes` | Integer | Root-filesystem `total - used` |

The free fields are calculated differences, **not** `virtual_memory().available`, `virtual_memory().free`, or `disk_usage('/').free`. Root-filesystem totals are not the sum of all disks. There are no formatted GB strings or CPU-temperature fields in this response, and the helper does not call a temperature-sensor API.

This route is host information, **not a database/readiness check**. Missing dependencies, platform/permission failures, or errors collecting memory or root-filesystem usage can produce HTTP `500`. Unsupported temperature sensors do not affect it because they are not queried.

Direct call, without Flask or generation:

```python
from apiendpoint.healthroute import health_route_function

result = health_route_function()
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

### Dashboard statistics

**`GET /dashboard`** calls `dashboard_route_function(dummy_database_file_path)` and exposes its dictionary under `records`. For an illustrative small dataset with 3 accounts, 5 posts, and 3 profiles:

```json
{
  "records": {
    "user_counts": 3,
    "post_counts": 5,
    "country_users": [
      {
        "country_code": "CAN",
        "country": "Canada",
        "user_counts": 1,
        "city_users": [
          {"city_code": "CA-ON", "city": "Ontario", "user_counts": 1, "user_names": ["Alex Jones"]}
        ]
      },
      {
        "country_code": "USA",
        "country": "United States",
        "user_counts": 2,
        "city_users": [
          {"city_code": "US-CA", "city": "California", "user_counts": 1, "user_names": ["Jane Doe"]},
          {"city_code": "US-NY", "city": "New York", "user_counts": 1, "user_names": ["John Smith"]}
        ]
      }
    ]
  }
}
```

| Field | Meaning |
| --- | --- |
| `user_counts` | Integer `COUNT(*)` from `users`, including all account statuses and accounts without profiles |
| `post_counts` | Integer `COUNT(*)` from `posts`, including all visibility values |
| `country_users` | List of country dictionaries with `country_code`, `country`, summed integer `user_counts`, and nested `city_users` |
| `country_users[].city_users` | List of four-field dictionaries: `city_code`, `city`, integer `user_counts`, and `user_names`, for each normalized country/subdivision-code pair |
| `country_users[].city_users[].user_names` | List of first/last display-name strings from profiles in that location; one entry per counted profile, including repeated names |

Country/subdivision totals and name lists count **profiles**, not a join to accounts, and may differ from the top-level `user_counts` in a partially populated or inconsistent database. SQL groups by **`user_country_code, user_city_code, user_first_name, user_last_name`** and orders by the two stored location codes ascending. Python first combines those name groups into one entry per normalized country/subdivision-code pair, then nests the entries under countries. Each country's `user_counts` equals the sum of its `city_users` counts, and each subdivision's `user_counts` equals `len(user_names)`.

Each display name uses **`str(first_name or 'Unknown').title()`** and **`str(last_name or 'Unknown').title()`**, joined by one space. A SQL name group's display name is repeated by that group's `COUNT(*)`; names are **not deduplicated**. Different stored names can also become identical after title-casing. Missing/empty name parts become `'Unknown'`, so both missing parts produce `'Unknown Unknown'`. These are not `profiles.user_name` values or stable identifiers, and the response contains no user IDs. Name-list ordering within a location is not guaranteed: the SQL `ORDER BY` does not include first/last names, and Python does not sort them.

Country/subdivision codes and location names use `str(value or 'Unknown')` for empty/SQL `NULL` results. SQL grouping and ordering happen **before** these fallbacks; Python grouping happens **after** them. Different raw country or subdivision codes that normalize to the same pair merge into **one** subdivision entry, combining counts and name lists, rather than producing duplicate displayed-code entries. The query does not group by country/subdivision names: inconsistent location names within a SQL group are selected by SQLite without normalization. Each combined subdivision keeps the location names from its first encountered row, and each country keeps the country name from its first encountered subdivision. Output follows query encounter order, not a separate sort of normalized codes or display names.

Despite the `city_users`/`city` names, generated values describe **ISO subdivisions**, not necessarily cities, and need not geographically match their country. The illustrative example uses matching locations for readability; the generator does not guarantee that relationship.

The helper opens **two separate connections**: one combined query counts accounts and posts, and the second groups profiles by location and first/last names. It requires `users`, `posts`, and `profiles`, including the four location columns and `user_first_name`/`user_last_name`, but does not query follows, reactions, comments, or logs. Existing empty tables return zero totals and `country_users: []`.

There is no shared snapshot between the queries, cache, filter, pagination, record limit, or table-selection parameter. `/dashboard?userid=<id>&records=1&fields=user_counts` still returns all location groups and their full name lists; these parameters are ignored and cannot suppress names. Adding names makes this an **unrestricted profile-name listing by stored location**, not anonymous aggregate statistics. The helper constructs all groups and one display-name entry per profile in memory; payload size grows with profile count. See [SampleAPIResponse/dashboard.json](SampleAPIResponse/dashboard.json) for a larger saved example.

Direct call:

```python
from apiendpoint.dashboardroute import dashboard_route_function

result = dashboard_route_function(
    dummy_database_file_path="database/DummySocialMedia.db",
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

For all seven table counts, use [read-only inspection](#read-only-count-and-integrity-checks), not this endpoint.

### Database-wide user details

**`GET /databasedetails`** calls `database_details_route_function(database_file_path)` and returns **`{"records": {"user_details": [...]}}`**. It first reads every non-NULL `users.user_id`, then independently assembles a full profile for each ID. Each list entry has the same three sections and nested field names as [Full-profile lookup](#full-profile-lookup): `user_profile_details`, `user_follow_details`, and `user_posts_details`.

An illustrative response for one account with a matching profile but no follows or posts is:

```json
{
  "records": {
    "user_details": [
      {
        "user_profile_details": {
          "user_id": "AbCdEf123456GhIj",
          "user_email": "jane@example.com",
          "user_is_verified": true,
          "user_account_status": "active",
          "user_first_name": "Jane",
          "user_last_name": "Doe",
          "user_name": "janedoe",
          "user_birth_date": "15-Jun-1995",
          "user_address": "123 Fictional Street",
          "user_country": "United States",
          "user_country_code": "USA",
          "user_city": "California",
          "user_city_code": "US-CA",
          "user_bio": "An illustrative fictional profile bio."
        },
        "user_follow_details": {
          "following_count": 0,
          "following_user_details": [],
          "followed_count": 0,
          "followed_user_details": []
        },
        "user_posts_details": {
          "post_counts": 0,
          "user_post_details": []
        }
      }
    ]
  }
}
```

| Request or database state | Behavior |
| --- | --- |
| `/databasedetails` | HTTP `200`, full details for every account when all required queries succeed |
| `/databasedetails?userid=<id>&records=1&fields=user_email` | All parameters ignored; still expands every account without field selection |
| Existing empty `users` table | HTTP `200`, `{"records": {"user_details": []}}`; no per-user queries run |
| Account without a matching profile | Included with default profile fields and empty follow/post detail lists; independently calculated follow/post counts can remain nonzero |
| Missing `users` or a failed per-user query | HTTP `500` with a message; no partial list is returned |

This is a **database-wide user view, not a raw database dump or table-count endpoint**. It enumerates accounts from `users`, not all profiles or orphaned content; it does not include `server_log`, password hashes, post/comment IDs, or row timestamps. Use SQLite for complete rows, table counts, and post/comment IDs. User IDs are available in `records.user_details[].user_profile_details.user_id` only when the account/profile join matches; otherwise that field is `'Unknown'`.

For `U` enumerated accounts, a successful call opens **`1 + 7 × U` separate SQLite connections**: one for the initial ID list and seven per account. The per-account stages query account/profile data, follows, authored posts with distinct reaction/comment counts, post-reaction identities, joined comments, and two conditional comment-reaction batches. The last two connections are opened even when their queries are skipped. With accounts present, the original six tables and current profile/comment columns are required; `comment_likes` is queried only for joined comments with non-NULL IDs. An empty `users` table bypasses those requirements, so an empty response is not a schema/readiness check.

The implementation repeats its per-user queries rather than calling `full_user_profile_route_function()`. There is no shared snapshot, explicit ordering, pagination, streaming, or limit. Batched comment queries are not chunked and can exceed SQLite's parameter limit. All account statuses and authored post visibility values are included, without authentication. The entire response is constructed in memory and serialized before logging; it can be much more expensive and expose more data than a single full-user-profile request.

Direct call with a separate sample database:

```python
from apiendpoint.databasedetailsroute import database_details_route_function

result = database_details_route_function(
    database_file_path="database/sample_social_media.db",
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"]["records"]["user_details"])
```

The helper returns `message["records"]` as an object containing the user list; `app.py` exposes that object under HTTP `records`. This differs from `/api/fulluserprofile`, whose single profile is under HTTP `user_details`. Direct calls do not log requests. See [SampleAPIResponse/databasedetails.json](SampleAPIResponse/databasedetails.json) for an expanded example.

### Posts by a user

**`GET /api/userposts?userid=<user-id>`** calls `user_posts_route_function(database_file_path, user_id)` and returns the helper's `message["records"]` under a single top-level `user_post_details` key:

```json
{
  "user_post_details": [
    {
      "post_title": "An illustrative fictional post title",
      "post_body": "First fictional paragraph.\n\nSecond fictional paragraph.\n\nThird fictional paragraph.",
      "like_counts": 2,
      "dislike_counts": 1,
      "comment_counts": 2
    }
  ]
}
```

Each record has exactly five fields:

| Field | JSON type | Source and meaning |
| --- | --- | --- |
| `post_title` | String | Stored title; empty/SQL `NULL` becomes `'Unknown'` |
| `post_body` | String | Stored body with the same fallback; generated paragraphs are separated by two newlines |
| `like_counts` | Integer | Reactions **received by this post** with `like_status = 'Like'` |
| `dislike_counts` | Integer | Reactions **received by this post** with `like_status = 'Dislike'` |
| `comment_counts` | Integer | All comments whose `post_id` matches this post, including comments without a matching commenter profile |

The helper uses **one connection and one parameterized query**, filtering by `WHERE p.user_id = ?` with three correlated count subqueries. It needs only `posts`, `likes`, and `comments`; it does **not** query `users`, `profiles`, or `comment_likes`, and does not read `comments.comment_id`. Posts without matching accounts/profiles can still appear. Although SQL selects `p.post_id` internally, the response omits it, along with the author's name/user ID, visibility, timestamps, comment text, and all reaction/comment ID lists.

All three counts come from the same SELECT as the post content. Post-reaction counts query `likes`, not `comment_likes`; comment-reaction counts are not included. Results have no explicit ordering.

| Request | Behavior with required tables present |
| --- | --- |
| `/api/userposts?userid=<user-id>` | HTTP `200`, **all** posts matching the stored author ID |
| `/api/userposts` or `/api/userposts?userid=` | HTTP `400` before calling the helper |
| `/api/userposts?userid=<unmatched-id>` | HTTP `200`, `{"user_post_details": []}` if no posts have that author ID; not HTTP `404` |
| `/api/userposts?userid=abc` or `?userid=%20` | Nonempty value accepted without format checks or whitespace trimming |
| `/api/userposts?user_id=<id>` | HTTP `400`; the HTTP parameter is exactly `userid` |
| `/api/userposts?userid=<id>&records=0&fields=post_title` | Extra parameters ignored; all matching posts and all five fields still returned |

There is no result limit, pagination, explicit ordering, field selection, or visibility/account-status enforcement. `records=abc` is ignored too; it does not produce the old invalid-integer error. Missing required tables or query errors produce HTTP `500`. An account can have no posts even when other users do.

Direct call:

```python
from apiendpoint.userpostsroute import user_posts_route_function

result = user_posts_route_function(
    database_file_path="database/DummySocialMedia.db",
    user_id="AbCdEf123456GhIj",  # Replace with an ID from this database.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"]["records"])
```

Both arguments are required. The Python keyword is `user_id`, not HTTP's `userid`. The helper itself does not enforce the HTTP route's missing/empty-ID check and does not log requests.

### Single-post lookup

**`GET /api/post?postid=<post-id>`** calls `post_route_function(database_file_path, post_id)` and returns its five-field `message` dictionary **inside a top-level `post_details` object**:

```json
{
  "post_details": {
    "post_title": "An illustrative fictional post title",
    "post_body": "First fictional paragraph.\n\nSecond fictional paragraph.\n\nThird fictional paragraph.",
    "like_counts": 2,
    "dislike_counts": 1,
    "post_comments": [
      {
        "user_name": "Jane Doe",
        "comment_content": "An illustrative fictional comment.",
        "comment_like_counts": 2,
        "comment_dislike_counts": 1
      },
      {
        "user_name": "John Smith",
        "comment_content": "Another illustrative fictional comment.",
        "comment_like_counts": 0,
        "comment_dislike_counts": 0
      }
    ]
  }
}
```

| Field | JSON type | Source and meaning |
| --- | --- | --- |
| `post_title` | String | Stored title; empty/SQL `NULL` or no matching post becomes `'Unknown'` |
| `post_body` | String | Stored body with the same fallback |
| `like_counts` | Integer | Reactions received by the matching post with status `'Like'`; zero if no post matches |
| `dislike_counts` | Integer | Reactions received by the matching post with status `'Dislike'`; zero if no post matches |
| `post_comments` | List | Matching comments inner-joined to commenter profiles, each with the four fields below |

| Comment field | JSON type | Source and meaning |
| --- | --- | --- |
| `user_name` | String | Commenter display name: first and last names each use `(value or 'Unknown').title()`, joined by one space; not `profiles.user_name` or an ID |
| `comment_content` | String | `str(comments.comment_content or 'Unknown')` |
| `comment_like_counts` | Integer | Rows in `comment_likes` for this comment with status `'Like'`; zero when absent |
| `comment_dislike_counts` | Integer | Rows in `comment_likes` for this comment with status `'Dislike'`; zero when absent |

Comments without a matching profile are omitted, so the length of `post_comments` can differ from `/api/userposts`'s `comment_counts`. Comment IDs are selected internally for reaction aggregation but are not returned. Post counts come from `likes`; the two nested comment counts come from `comment_likes` and are not added to the post counts.

The helper uses **one connection for two parameterized queries**: fetch the post with positive/negative reaction counts, then fetch comments joined to `profiles`, including `comments.comment_id`. If any joined comment has a non-NULL ID, it opens **a second connection for one batched query** against `comment_likes`, grouping by `comment_id, like_status`. The `IN` clause has one bound placeholder per comment ID; IDs are not interpolated into SQL. With no such IDs, it skips that query/connection and does not require the `comment_likes` table. It always requires `posts`, `likes`, `comments` (including `comment_id`), and `profiles`, but does not query `users` or `follows`. There is no author-profile join for the post itself or explicit ordering. The separate SELECTs are not enclosed in an explicit shared read transaction, so concurrent writes can produce inconsistent snapshots.

| Request | Behavior with required tables present |
| --- | --- |
| `/api/post?postid=<existing-post-id>` | HTTP `200`, `post_details` containing the complete five-field object |
| `/api/post` or `/api/post?postid=` | HTTP `400` before calling the helper |
| `/api/post?postid=<unmatched-id>` | HTTP `200`, placeholder title/body and zero reaction counts; not HTTP `404` |
| `/api/post?postid=abc` or `?postid=%20` | Nonempty value accepted without format checks or whitespace trimming |
| `/api/post?post_id=<id>` or `/api/post?userid=<id>` | HTTP `400`; the HTTP parameter is exactly `postid` |
| `/api/post?postid=<id>&records=0&fields=post_title` | Extra parameters ignored; complete object still returned |

For an unmatched ID without associated comments, the response is:

```json
{
  "post_details": {
    "post_title": "Unknown",
    "post_body": "Unknown",
    "like_counts": 0,
    "dislike_counts": 0,
    "post_comments": []
  }
}
```

Comments are queried independently by the requested ID: orphaned comments with matching profiles can appear, including their comment-reaction counts, even if the post does not exist. Post-reaction counts are zero when no post row matches, even if orphaned post reactions exist. Database/query errors return HTTP `500`, not a partial result. The response omits post/author/comment IDs, reacting-user ID lists, the author's name, visibility, timestamps, and a separate `comment_counts`. There is no comment pagination, explicit ordering, authentication, or visibility policy. Many joined comments can also exceed SQLite's bound-parameter limit in the batched reaction query; the helper does not chunk it.

#### Obtain a post ID

No endpoint returns `post_id`. Run this read-only query from the repository root:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
with closing(sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)) as connection:
    row = connection.execute("SELECT post_id FROM posts ORDER BY id LIMIT 1").fetchone()
if row is None:
    raise SystemExit("No post was found.")
print(row[0])
PY
```

Regeneration creates new IDs. The read-only connection refuses to create a missing file.

Direct helper call:

```python
from apiendpoint.postroute import post_route_function

result = post_route_function(
    database_file_path="database/DummySocialMedia.db",
    post_id="MnOpQr789012StUv",  # Replace with an ID from this database.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required. Use `database_file_path`, not `dummy_database_file_path`, and `post_id`, not HTTP's `postid` or the removed `records_limit`. The helper does not enforce the route's missing/empty-ID check or log requests.

### Profile lookup

**`GET /api/profile?userid=<user-id>`** calls `profile_route_function(database_file_path, user_id)`. The route returns the helper's eleven-field `message` dictionary **inside a top-level `user_details` object**:

```json
{
  "user_details": {
    "user_first_name": "Jane",
    "user_last_name": "Doe",
    "user_bio": "An illustrative fictional profile bio.",
    "country_code": "USA",
    "city_code": "US-CA",
    "post_counts": 2,
    "like_counts": 2,
    "dislike_counts": 1,
    "comment_counts": 3,
    "following_counts": 2,
    "followed_counts": 1
  }
}
```

| Field | JSON type | Source and meaning |
| --- | --- | --- |
| `user_first_name` | String | Joined account/profile first name; empty/SQL `NULL` or no match becomes `'Unknown'` |
| `user_last_name` | String | Joined profile last name with the same fallback; stored capitalization is preserved |
| `user_bio` | String | Joined `profiles.user_bio`; empty/SQL `NULL` or no matching profile becomes `'Unknown'` |
| `country_code` | String | `profiles.user_country_code`; generated ISO 3166-1 alpha-3 code or `'Unknown'` |
| `city_code` | String | `profiles.user_city_code`; generated ISO 3166-2 subdivision code or `'Unknown'` |
| `post_counts` | Integer | All posts whose `user_id` matches the requested ID |
| `like_counts` | Integer | Post reactions **made by** the user with status `'Like'`, not likes received by their posts |
| `dislike_counts` | Integer | Post reactions **made by** the user with status `'Dislike'` |
| `comment_counts` | Integer | Comments **made by** the user, not comments received by their posts |
| `following_counts` | Integer | Follow rows with `follower_user_id` equal to the requested ID: how many accounts they follow, not their followers |
| `followed_counts` | Integer | Follow rows with `following_user_id` equal to the requested ID: how many accounts follow them |

The eleven fields are **five strings and six integer counts**. The spellings **`post_counts`, `like_counts`, `dislike_counts`, `comment_counts`, `following_counts`, and `followed_counts`** match the current code exactly; dashboard also uses `post_counts`. The response includes the bio and both follow directions, but no activity ID lists, nested post/comment objects, followed-user names, email, username, birth date, address, country/city name, own user ID, account status, or timestamps. Comment reactions are not queried or counted. Despite its name, `city_code` identifies a subdivision, not necessarily a city, and need not belong to `country_code`.

The helper opens and closes **three separate connections** on success:

1. Join `users` and `profiles` and fetch names, bio, and location codes for `u.user_id = ?`.
2. Independently count positive and negative post reactions, comments, and posts.
3. Compute following and followed counts using two conditional sums over `follows`, filtering rows where either endpoint equals the requested ID, **without joining other accounts/profiles**.

The original six social-media tables are needed; `profiles` must include `user_bio` and both location-code columns. The helper does not read `comments.comment_id` or query `comment_likes`. Counts do not depend on finding a matching account/profile and can include orphaned rows. An account without a profile gets `'Unknown'` names/bio/codes but can retain counts. Missing follow rows produce SQL `NULL` sums, converted to zero; a self-follow inserted manually contributes to both counts. The separate connections do not provide one shared snapshot. All lookup values use parameterized queries; no ID format or account-status validation is performed by the helper.

| Request | Behavior |
| --- | --- |
| `/api/profile?userid=<existing-user-id>` | HTTP `200`, `user_details` containing the complete eleven-field object |
| `/api/profile` or `/api/profile?userid=` | HTTP `400` before calling the helper |
| `/api/profile?userid=<unmatched-id>` | HTTP `200`, `user_details` with `'Unknown'` names/bio/codes and normally zero counts in a consistent generated dataset; **not** HTTP `404` |
| `/api/profile?userid=abc` or `?userid=%20` | Nonempty value accepted without length/format checks or whitespace trimming |
| `/api/profile?user_id=<id>` | HTTP `400`; the HTTP parameter is exactly `userid` |
| `/api/profile?userid=<id>&records=0&fields=user_first_name` | `records`/`fields` ignored; full object still returned |

For an unmatched ID with no associated activity, the complete response is:

```json
{
  "user_details": {
    "user_first_name": "Unknown",
    "user_last_name": "Unknown",
    "user_bio": "Unknown",
    "country_code": "Unknown",
    "city_code": "Unknown",
    "post_counts": 0,
    "like_counts": 0,
    "dislike_counts": 0,
    "comment_counts": 0,
    "following_counts": 0,
    "followed_counts": 0
  }
}
```

Database/query errors return HTTP `500`, not a partial summary. No authentication or post-visibility policy is enforced.

#### Obtain a user ID

`/databasedetails` lists user IDs as part of full profiles, but expands every account and its authored content. For a smaller lookup, obtain one matching ID with this read-only query from the repository root:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
with closing(sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)) as connection:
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

Copy the ID into the `userid` query parameter. Regeneration creates new IDs, so IDs from an older run may no longer match. The read-only connection refuses to create a missing file.

Direct helper call:

```python
from apiendpoint.profileroute import profile_route_function

result = profile_route_function(
    database_file_path="database/DummySocialMedia.db",
    user_id="AbCdEf123456GhIj",  # Replace with an ID from this database.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"])
```

Both arguments are required. The Python keyword is `user_id`, not HTTP's `userid`. The helper does not enforce the route's missing/empty-ID check: an empty unmatched string can return `SUCCESS` with placeholders and independently queried counts. Direct calls do not log requests.

### Full-profile lookup

**`GET /api/fulluserprofile?userid=<user-id>`** calls `full_user_profile_route_function(database_file_path, user_id)` and returns its `message` dictionary inside **`user_details`**. Unlike `/api/profile`, this is a detailed account-and-authored-content view with exactly three sections: `user_profile_details`, `user_follow_details`, and `user_posts_details`.

An illustrative response with one authored post, one comment, one follow in each direction, and positive/negative reactions is:

```json
{
  "user_details": {
    "user_profile_details": {
      "user_id": "AbCdEf123456GhIj",
      "user_email": "jane@example.com",
      "user_is_verified": true,
      "user_account_status": "active",
      "user_first_name": "Jane",
      "user_last_name": "Doe",
      "user_name": "janedoe",
      "user_birth_date": "15-Jun-1995",
      "user_address": "123 Fictional Street",
      "user_country": "United States",
      "user_country_code": "USA",
      "user_city": "California",
      "user_city_code": "US-CA",
      "user_bio": "An illustrative fictional profile bio."
    },
    "user_follow_details": {
      "following_count": 1,
      "following_user_details": [
        {"following_user_id": "ZyXwVu987654TsRq", "following_user_name": "John Smith"}
      ],
      "followed_count": 1,
      "followed_user_details": [
        {"followed_user_id": "QrStUv345678WxYz", "followed_user_name": "Alex Jones"}
      ]
    },
    "user_posts_details": {
      "post_counts": 1,
      "user_post_details": [
        {
          "post_title": "An illustrative fictional post title",
          "post_body": "First fictional paragraph.\n\nSecond fictional paragraph.\n\nThird fictional paragraph.",
          "post_visibility": "private",
          "post_like_counts": 1,
          "post_like_user_details": [
            {"post_like_user_id": "ZyXwVu987654TsRq", "post_like_user_name": "John Smith"}
          ],
          "post_dislike_counts": 1,
          "post_dislike_user_details": [
            {"post_dislike_user_id": "QrStUv345678WxYz", "post_dislike_user_name": "Alex Jones"}
          ],
          "post_comments_details": {
            "post_comment_counts": 1,
            "post_comment_details": {
              "post_comment": [
                {
                  "post_comment_content": "An illustrative fictional comment.",
                  "post_comment_user_name": "John Smith",
                  "post_comment_like_counts": 1,
                  "post_comment_like_user_details": [
                    {"post_comment_like_user_id": "AbCdEf123456GhIj", "post_comment_like_user_name": "Jane Doe"}
                  ],
                  "post_comment_dislike_counts": 1,
                  "post_comment_dislike_user_details": [
                    {"post_comment_dislike_user_id": "QrStUv345678WxYz", "post_comment_dislike_user_name": "Alex Jones"}
                  ]
                }
              ]
            }
          }
        }
      ]
    }
  }
}
```

#### Account/profile section

`user_profile_details` has **fourteen fields: thirteen strings and one Boolean**. The query inner-joins `users` and `profiles`; a stored account without a matching profile takes the unmatched-profile branch.

| Field | Source and fallback |
| --- | --- |
| `user_id` | `users.user_id`; `'Unknown'` when no joined profile is found |
| `user_email` | `users.user_email`; empty/SQL `NULL` or no match becomes `'default@default.com'` |
| `user_is_verified` | JSON Boolean: `str(value).lower() == 'true'`; SQL `NULL` or no match becomes `false` |
| `user_account_status` | Stored status; empty/SQL `NULL` or no match becomes `'active'`; no status filtering |
| `user_first_name` | Stored first name; empty/SQL `NULL` or no match becomes `'Unknown'` |
| `user_last_name` | Stored last name with the same fallback; stored capitalization is preserved |
| `user_name` | SQLite's generated username with the same `'Unknown'` fallback |
| `user_birth_date` | SQLite's generated `DD-Mon-YYYY` string; empty/SQL `NULL` or no match becomes `'01-Jan-1900'` |
| `user_address` | Stored address or `'Unknown'` |
| `user_country` | Stored country name or `'Unknown'` |
| `user_country_code` | Stored country alpha-3 code or `'Unknown'`; not compact profile's `country_code` |
| `user_city` | Stored subdivision name or `'Unknown'`; not necessarily a city |
| `user_city_code` | Stored subdivision code or `'Unknown'`; not compact profile's `city_code` |
| `user_bio` | Stored bio or `'Unknown'` |

The verification conversion does not trim whitespace and does not convert arbitrary truthy values to `true`. This endpoint does **not** return the password hash, individual birth-day/month/year columns, or timestamps. Country/subdivision/address values remain independently generated, not geographically validated.

#### Follow section

| Field in `user_follow_details` | Meaning |
| --- | --- |
| `following_count` | Number of follow rows where this user is `follower_user_id`: accounts they follow |
| `following_user_details` | List of `following_user_id` and `following_user_name` objects for those accounts |
| `followed_count` | Number of follow rows where this user is `following_user_id`: their followers |
| `followed_user_details` | List of `followed_user_id` and `followed_user_name` objects for those followers |

These **singular** `following_count`/`followed_count` keys differ from `/api/profile`'s `following_counts`/`followed_counts`. Both ends of `follows` are left-joined to profiles, so missing related profiles still produce identities with `'Unknown Unknown'` display names. Each display name title-cases first and last names independently and joins them with one space. A manually inserted self-follow contributes to both directions. For a matching account/profile, each count equals the corresponding list length; the unmatched branch is an exception described below.

#### Authored-post and comment sections

`user_posts_details` contains integer **`post_counts`** and list **`user_post_details`**. It includes all posts whose stored `user_id` matches the requested ID, regardless of visibility or account status. These are the user's **authored posts**, not a list of posts they reacted to or comments they made elsewhere.

Each `user_post_details` entry has exactly eight fields:

| Field | Meaning |
| --- | --- |
| `post_title` | Stored title or `'Unknown'` |
| `post_body` | Stored body or `'Unknown'` |
| `post_visibility` | Stored visibility or `'Unknown'`; returned but not enforced |
| `post_like_counts` | Count of distinct `likes.id` rows with status `'Like'` received by this post |
| `post_like_user_details` | Matching-profile reacting users as `post_like_user_id`/`post_like_user_name` objects |
| `post_dislike_counts` | Count of distinct `likes.id` rows with status `'Dislike'` received by this post |
| `post_dislike_user_details` | Matching-profile reacting users as `post_dislike_user_id`/`post_dislike_user_name` objects |
| `post_comments_details` | Object containing `post_comment_counts` and nested `post_comment_details` |

The post query left-joins both reactions and comments and uses `COUNT(DISTINCT ...)` to avoid multiplying counts across the joins. **`post_comment_counts` counts distinct non-NULL `comments.comment_id` values**, not `comments.id` or all rows as `/api/userposts` does. On the current schema, comment IDs are required and unique, but older/inconsistent schemas can behave differently.

The comment list is at **`user_details.user_posts_details.user_post_details[].post_comments_details.post_comment_details.post_comment`**. `post_comment_details` is an object, and its `post_comment` field is the list. Each comment has exactly six fields:

| Comment field | Meaning |
| --- | --- |
| `post_comment_content` | Stored comment text or `'Unknown'` |
| `post_comment_user_name` | Commenter first/last display name, title-cased as above; not their generated username |
| `post_comment_like_counts` | Number of `comment_likes` rows for this comment with status `'Like'` |
| `post_comment_like_user_details` | Matching-profile reacting users as `post_comment_like_user_id`/`post_comment_like_user_name` objects |
| `post_comment_dislike_counts` | Number of `comment_likes` rows for this comment with status `'Dislike'` |
| `post_comment_dislike_user_details` | Matching-profile reacting users as `post_comment_dislike_user_id`/`post_comment_dislike_user_name` objects |

Comments require an inner join to commenter profiles; comments lacking a profile are omitted even though the post's `post_comment_counts` can include their IDs. Reaction **counts** include rows without reacting-user profiles, but reaction **identity lists** require profiles, so counts can exceed list lengths. A SQL `NULL` comment ID gets zero comment-reaction counts and empty reaction lists. The helper returns reacting-user IDs but omits **post IDs, comment IDs, and the comment author's ID**. Obtain post/comment IDs from SQLite.

#### Requests, unmatched users, and query behavior

| Request | Behavior with required schema present |
| --- | --- |
| `/api/fulluserprofile?userid=<existing-user-id>` | HTTP `200`, the three-section object under `user_details` |
| `/api/fulluserprofile` or `/api/fulluserprofile?userid=` | HTTP `400` before calling the helper; same missing-`userid` message as `/api/profile` |
| `/api/fulluserprofile?userid=<unmatched-id>` | HTTP `200`, default account/profile fields and normally empty follow/post lists; not HTTP `404` |
| `/api/fulluserprofile?userid=abc` or `?userid=%20` | Nonempty values accepted without format checks or trimming |
| `/api/fulluserprofile?user_id=<id>` | HTTP `400`; the HTTP parameter is exactly `userid` |
| `/api/fulluserprofile?userid=<id>&records=0&fields=user_email` | Extra parameters ignored; no limit or field selection |

For an unmatched ID with no associated follows/posts, `user_profile_details` contains the fallbacks in the table above, `user_follow_details` contains zero counts and empty lists, and `user_posts_details` contains `post_counts: 0` and `user_post_details: []`. **If no account/profile join matches, the helper suppresses all follow/post detail lists even when independently queried follow/post counts are nonzero.** It still executes the other queries first, so missing tables/query failures return HTTP `500` rather than that default object.

On success, the helper opens and closes **seven separate connections** and runs five unconditional queries plus two conditional queries:

1. Account/profile details from `users JOIN profiles`.
2. Both follow directions with left-joined profile names.
3. Authored posts with distinct positive/negative reaction and comment-ID counts.
4. Profile-joined post-reaction user identities.
5. Profile-joined comments on the authored posts.
6. Batched comment-reaction counts, only when the joined comments have non-NULL IDs.
7. Batched comment-reaction user identities, under the same condition; both conditional stages still open/close a connection when skipping their query.

It always queries `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` (including `comment_id`), and queries `comment_likes` only when that nonempty comment-ID list exists. All lookup values are bound parameters. Each batch has one SQLite placeholder per comment ID and is not chunked. There is no shared snapshot across connections, cache, pagination, explicit ordering, authentication, or visibility policy. Any failed stage returns an error instead of partial details. Compared with the compact profile, this endpoint can produce substantially larger payloads and more expensive joins/list construction.

Direct call with a separate sample database:

```python
from apiendpoint.fulluserprofileroute import full_user_profile_route_function

result = full_user_profile_route_function(
    database_file_path="database/sample_social_media.db",
    user_id="AbCdEf123456GhIj",  # Replace with an ID from this database.
)
if result["status"] != "SUCCESS":
    raise RuntimeError(result["message"])
print(result["message"]["user_profile_details"])
print(result["message"]["user_follow_details"])
print(result["message"]["user_posts_details"])
```

Both arguments are required; use Python's `user_id`, not HTTP's `userid`, and `database_file_path`, not `dummy_database_file_path`. Direct calls do not enforce the HTTP missing/empty-ID check or write request logs. The saved [SampleAPIResponse/fulluserprofile.json](SampleAPIResponse/fulluserprofile.json) provides a larger illustrative response.

### HTTP errors and server settings

Missing/empty `userid` on `/api/profile`, `/api/fulluserprofile`, or `/api/userposts` returns HTTP `400`:

```json
{
  "message": "Missing userid Parameter; Provide A Valid User Identifier."
}
```

Missing/empty `postid` on `/api/post` returns HTTP `400`:

```json
{
  "message": "Missing postid Parameter; Provide A Valid Post Identifier."
}
```

All eight handlers map helper `ERROR` results or caught route exceptions to HTTP `500` with `{"message": "<error text>"}`; an unexpected helper status produces `{"message": "Unknown Status"}` with HTTP `500`. Helper errors and caught exceptions print component/step diagnostics; explicit parameter-validation failures do not. Internal metadata is never included in these HTTP bodies. Unknown paths and unsupported methods use Flask's default responses, which are not necessarily JSON and bypass this logging code. No current route parses `records` or returns the old invalid-integer message.

The development server uses `debug=True` and `use_reloader=False`. Restart after source changes; never expose its debugger to untrusted networks.

## Request logging

`db_table_create()` creates `server_log` in `log/ServerLog.db` before the social-media tables. Each explicit response in the eight handlers calls `write_server_log()` before returning, including HTTP `400` and `500` responses. Unmatched profile/full-profile/post IDs, empty database-wide user lists, and empty user-post result lists are logged as `200` when their queries succeed.

### Recorded metadata

| Column | SQLite type | Written value |
| --- | --- | --- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `method` | `TEXT` | `request.method`; permits only `GET`/`POST` |
| `request_http_headers` | `TEXT` | `json.dumps(dict(request.headers))`; default `'{}'` |
| `endpoint` | `TEXT` | `request.path`, such as `/health` or `/api/profile` |
| `parameter` | `TEXT` | `urlencode(request.args)` without a leading `?`; empty string when absent |
| `status_code` | `INTEGER` | Explicit response status; permits only `200`, `400`, or `500` |
| `response_http_headers` | `TEXT` | `json.dumps(dict(response[0].headers))`; default `'{}'` |
| `response_size_in_bytes` | `INTEGER` | `len(response[0].get_data())`; default `0`; logger applies `int()` |
| `client_ip` | `TEXT` | `request.remote_addr`, or `'unknown'` |
| `row_inserted_at` | `TEXT` | Time-zone-aware ISO 8601 timestamp in `Asia/Kolkata` |

All columns except `id` are `NOT NULL`. There are no foreign keys to synthetic accounts. Headers are JSON **text**, not separate rows; decode with `json.loads()`. The schema does not validate JSON or require a non-negative size. Direct callers must supply sensible values.

Header snapshots are taken inside handlers, before later Flask/middleware processing. Converting headers and query arguments to dictionaries/re-encoded strings does not preserve every repeated value or the original raw query string. The client IP is the connection address seen by Flask; no proxy-header handling is configured.

Response size measures serialized **body bytes**, excluding headers and transport overhead—not Python character count, database size, or delivered bytes. Neither request nor response bodies, request duration, nor startup/generation diagnostics are stored.

### Retention and limitations

- **Server restarts preserve logs; successful generator resets remove them.** There is no rotation, pruning, retention limit, or log-viewing endpoint. The two deletions share one `try` block: failure deleting the dataset skips log deletion; failure deleting the log can happen after the dataset was removed.
- **Logging is synchronous.** Each call opens a connection, inserts one row, commits, and closes on success.
- **Returned errors are ignored by handlers.** The logger returns `None` on success or an `ERROR` dictionary on failure. `app.py` does not inspect it, so a missing log need not mean a failed HTTP request.
- **Failure cleanup is incomplete.** An insertion error returns without explicitly closing or rolling back the connection. A failed write can retain a lock until cleanup and affect later logging attempts; restarting the server process releases its connections without resetting databases.
- **This is not a complete access log.** Flask-generated `404`, `405`, and automatic `OPTIONS` bypass these handlers. Flask automatically allows `HEAD` for GET routes, but the handler's logging attempt violates the table's `GET`/`POST` check. No POST route is registered.
- **No automatic initialization.** A missing file may be created empty by SQLite, but the logger does not create `server_log` or its parent directory.
- **Logs are sensitive plaintext data.** Parameters, IPs, and header snapshots can contain authorization tokens/cookies. There is no encryption, redaction, or automatic expiration; avoid real credentials and manage access yourself.

### Compatibility with older log databases

Older `server_log` tables may lack the two header columns or `response_size_in_bytes`. Restarting Flask or calling `db_table_create()` again does not add columns. The logger returns an insertion error, which the handlers silently ignore.

Stop database users, back up the log file, inspect `PRAGMA table_info(server_log);`, and apply **only statements for missing columns**, once each, to the current log database with a SQLite client:

```sql
ALTER TABLE server_log ADD COLUMN request_http_headers TEXT NOT NULL DEFAULT '{}';
ALTER TABLE server_log ADD COLUMN response_http_headers TEXT NOT NULL DEFAULT '{}';
ALTER TABLE server_log ADD COLUMN response_size_in_bytes INTEGER NOT NULL DEFAULT 0;
```

Existing rows get defaults, not recovered historical headers/sizes. Do not rerun a statement for a column already present. Destructive generation replaces **both** databases; it is not a log-only migration.

### Read-only log inspection

After at least one handled GET:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

log_path = Path("log/ServerLog.db").resolve()
with closing(sqlite3.connect(f"{log_path.as_uri()}?mode=ro", uri=True)) as connection:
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

This requires the current log schema and refuses to create a missing file. A direct logging example, after schema initialization:

```python
import json
from log.writeserverlog import write_server_log

response_body = json.dumps({"user_post_details": []}).encode("utf-8")
result = write_server_log(
    log_database_file_path="log/ServerLog.db",
    request_method="GET",
    request_http_headers=json.dumps({"Accept": "application/json"}),
    request_path="/api/userposts",
    request_parameter="userid=AbCdEf123456GhIj",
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

All nine arguments are required; schema defaults do not supply Python arguments. This records illustrative metadata without sending a request or storing the body. The helper stores supplied header strings without parsing or redacting them.

## Database schema

`createrecords/dbtablecreate.py` defines seven tables in `DummySocialMedia.db`; `ServerLog.db` contains the separate [log schema](#recorded-metadata). There is no author-mapping table: posts store authors directly. Post reactions remain in `likes`; comment reactions use `comment_likes`.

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
    comments ||..o{ comment_likes : receives
    profiles ||..o{ comment_likes : reacts
```

The dotted lines are non-identifying relationships: tables have their own `id` primary keys. These are **declared**, not necessarily enforced, relationships. Every foreign key specifies `ON DELETE CASCADE`, but project connections do not enable `PRAGMA foreign_keys = ON`; do not assume referential integrity or cascading deletion is active.

### Shared columns

Every social-media table includes:

| Column | Type | Definition |
| --- | --- | --- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `row_created_at` | `TEXT` | `NOT NULL`, no default; callers supply the insertion timestamp |

Generators use time-zone-aware `Asia/Kolkata` ISO 8601 text. The schema does not generate or validate timestamp formats. Logs instead require `row_inserted_at`.

### Accounts: `users`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 16 characters |
| `user_email` | `TEXT` | Required; default `'default@default.com'`; `LIKE '%@%'`; not unique |
| `user_password_hash` | `TEXT` | Required; at most 100 characters |
| `user_is_verified` | `TEXT` | Default `'false'`; non-null values must be `'true'`/`'false'` |
| `user_account_status` | `TEXT` | Default `'active'`; non-null values must be `'active'`, `'suspended'`, or `'deleted'` |

Verification/status are not declared `NOT NULL`. Verification is text, not a Boolean/integer flag. The email check only requires `@`, not comprehensive validation. Status is metadata: `'deleted'` does not physically delete an account or exclude it from generation/API queries. No endpoint returns password hashes.

### Profiles: `profiles`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 16 characters; references `users.user_id` |
| `user_first_name` | `TEXT` | Required; default `'Unknown'` |
| `user_last_name` | `TEXT` | Optional; default `'Unknown'`; explicit SQL `NULL` allowed |
| `user_name` | `TEXT` | Stored generated column from first/last names |
| `user_birth_day` | `INTEGER` | Required; default `1`; range `1`–`31` |
| `user_birth_month` | `INTEGER` | Required; default `1`; range `1`–`12` |
| `user_birth_year` | `INTEGER` | Required; default `1900`; minimum `1900` |
| `user_birth_date` | `TEXT` | Stored generated `DD-Mon-YYYY` value |
| `user_address` | `TEXT` | Required; default `'Unknown'` |
| `user_country` | `TEXT` | Required; default `'Unknown'` |
| `user_country_code` | `TEXT` | Required; default `'Unknown'`; generator supplies country alpha-3 code |
| `user_city` | `TEXT` | Required; default `'Unknown'`; generator supplies subdivision name |
| `user_city_code` | `TEXT` | Required; default `'Unknown'`; generator supplies subdivision code |
| `user_bio` | `TEXT` | Required; default `'Unknown'` |

SQLite derives the username using:

```sql
lower(user_first_name || coalesce(user_last_name, ''))
```

There is no separator or uniqueness constraint on usernames. SQLite formats `user_birth_date` with `printf('%02d-%s-%04d', ...)` and a fixed English `Jan`–`Dec` mapping, such as `15-Jun-1995`. Omit both generated columns from manual assignments; change their source name/date columns instead.

Checks validate date components individually, not complete calendar dates: manual `31-Feb-1995` values can be stored. The generator handles month lengths/leap years. `/api/fulluserprofile` and `/databasedetails` return stored formatted birth dates without validating them; `/api/profile` omits birth dates. There is no stored `user_age` column.

Location codes are ordinary writable text, not generated columns or foreign keys. The schema validates neither ISO membership nor geographic consistency. The generator samples a country name/alpha-3 pair and independently samples a subdivision name/code pair from **all** `pycountry.subdivisions`. A subdivision may be a state/province/district, need not be a city, and need not belong to the generated country; addresses are also independent. `/api/profile` exposes the two codes, not the location names; `/api/fulluserprofile` and `/databasedetails` expose both names and codes.

### Directed relationships: `follows`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `follower_user_id` | `TEXT` | Required, 16 characters; references `users.user_id` |
| `following_user_id` | `TEXT` | Required, 16 characters; references `users.user_id` |

`UNIQUE (follower_user_id, following_user_id)` prevents duplicate directed pairs. The schema does not prohibit self-follows, but the generator excludes them. Both directions may exist.

### Content: `posts`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, unique, 16 characters |
| `user_id` | `TEXT` | Required, 16 characters; references `profiles.user_id` |
| `post_title` | `TEXT` | Required; default `'Unknown'` |
| `post_body` | `TEXT` | Required; default `'Unknown'` |
| `post_visibility` | `TEXT` | Default `'public'`; non-null values: `'public'`, `'followers'`, `'private'` |

The table also declares `UNIQUE (post_id, user_id)`. Visibility is nullable metadata, not enforced authorization.

### Reactions: `likes`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, 16 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, 16 characters; references `profiles.user_id` |
| `like_status` | `TEXT` | Required; exactly `'Like'` or `'Dislike'` |

`UNIQUE (post_id, user_id)` allows at most one reaction per user–post pair. Status spelling/case matters.

### Discussion: `comments`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `comment_id` | `TEXT` | Required, unique, exactly 16 characters; stable reference for comment reactions within this dataset |
| `post_id` | `TEXT` | Required, 16 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, 16 characters; references `profiles.user_id` |
| `comment_content` | `TEXT` | Required |

No unique user–post constraint exists, so one user can comment repeatedly on one post. There is no reply/thread model.

### Comment reactions: `comment_likes`

| Column | Type | Constraints/purpose |
| --- | --- | --- |
| `comment_id` | `TEXT` | Required, exactly 16 characters; references `comments.comment_id` |
| `user_id` | `TEXT` | Required, exactly 16 characters; references `profiles.user_id` |
| `like_status` | `TEXT` | Required; exactly `'Like'` or `'Dislike'` |

Like the other social-media tables, this table also has `id` and required `row_created_at`. `UNIQUE (comment_id, user_id)` permits at most one reaction per user–comment pair. Both foreign keys declare `ON DELETE CASCADE`, subject to the enforcement limitation above. `/api/post` queries this table for reaction counts on comments with matching commenter profiles; `/api/fulluserprofile` and `/databasedetails` also return matching-profile reacting-user identities for comments on authored posts. Use SQLite for full rows and comment IDs.

## Data-generation modules

The following describes successful calls on a fresh schema unless noted. All six record generators supply `row_created_at` timestamps and use `secrets` for identifiers/relationship choices; Faker supplies content. They do not initialize missing tables.

### Accounts and profiles: `users_generator()`

The function has two separately committed phases:

1. **Accounts:** generate collision-checked 16-character IDs, Faker emails, an Argon2 hash of the **user ID itself**, random verification text and account status, and timestamps.
2. **Profiles:** fetch **all IDs in `users`**, generate first/last names, valid date components, street address, country/subdivision names and codes, bio, and a separate timestamp per profile. SQLite supplies username/birth-date generated columns.

Birth years are hard-coded to `1900`–`2024`, inclusive, with month lengths and leap years respected. Bios use `Faker.text(max_nb_chars=200)` with newlines replaced by spaces. Empty names, addresses, and bios fall back to `'Unknown'`.

Each profile makes up to **100 location attempts**. An attempt obtains `Faker.country()`, looks up `.alpha_3` with `pycountry.countries.lookup(...)`, then rebuilds the full subdivision list and samples one entry's `.name`/`.code`. Failed country lookup skips subdivision sampling. Exceptions, empty values, or literal `'Unknown'` values restart the attempt; exhausting attempts sets **all four location fields** to `'Unknown'` without failing the stage. Successful lookup preserves the original Faker country name. Neither subdivision nor street address is constrained to the country.

The password hasher uses:

| Parameter | Value |
| --- | --- |
| `time_cost` | `3` |
| `memory_cost` | `65536` KiB (about 64 MiB) |
| `parallelism` | `4` |
| `hash_len` | `32` bytes |
| `salt_len` | `16` bytes |

The default algorithm is Argon2id. Hashing the publicly stored user ID is **not a secure real-account credential design**.

After the account commit, the function prints the requested account count before profiles are attempted. Its final returned success message reports the requested `user_count` as the profile count, not an independent insertion count. **Reruns are not upserts:** a second call can commit new accounts, then fail trying to re-create profiles for already-profiled accounts, leaving new accounts without profiles.

### Follows: `followers_generation()`

Loads all account IDs and makes `followers_count` attempts. Each chooses a follower and a different account to follow, skipping pairs already sampled **within this call** without retrying the attempt. The insertion loop commits once and reports the actual inserted count.

For `U` users and `F` non-negative attempts, at most `min(F, U × (U - 1))` pairs are inserted; some accounts may have no followers. One user produces no follows; positive attempts with no users fail during random selection. Existing database pairs are not loaded into the set, so repeated calls can violate uniqueness. Negative counts make no attempts.

### Posts: `posts_generator()`

- Requires at least one account even when `post_count=0`.
- Generates collision-checked 16-character post IDs and chooses authors from `users`.
- Builds capitalized titles from **10–20 Faker words**.
- Builds **3–5 paragraphs**, each with **50–100 Faker words**, ending in a period and separated by two newlines.
- Uses `'Unknown'` if assembled title/body text is empty.
- Randomly chooses `'public'`, `'followers'`, or `'private'` visibility.
- Commits once after insertion; successful repeated calls append new posts.

Text is random word-based content, not guaranteed coherent. Authors are chosen from accounts, while the foreign key references profiles: generate matching profiles first. No account-status or visibility-aware sampling is implemented.

### Reactions: `post_likes()`

With existing users/posts and a non-negative target, a successful fresh call inserts:

```text
reaction_count = min(post_likes_count, number_of_posts × number_of_users)
```

The function loads IDs from `posts` and `users`, **loads existing `(post_id, user_id)` pairs from `likes` into its set**, and retries duplicate samples until it has inserted the capped number of **new** reactions. Unlike follows, duplicates do not consume a fixed attempt budget. Each new pair independently gets `'Like'` or `'Dislike'`; one commit follows the loop, and the success message reports newly inserted reactions.

The example/fallback target is `min(1000, 100 × 2000) = 1,000`, or 0.5% of possible pairs. Requesting 200,000 or more with those counts creates a full matrix and is much more expensive. The target is not a per-user/per-post quota. Users can react to their own posts, and some users/posts may have no reactions.

The function checks for posts, then users, **even for `post_likes_count=0`**. Zero/negative targets insert none when prerequisites exist. The Python argument is `post_likes_count`, not the removed `likes_count`.

> [!WARNING]
> **Reruns can loop indefinitely.** The target is `min(post_likes_count, users × posts)` **new** rows, but the cap does not subtract existing pairs. For a consistent database, if that target exceeds the number of unused pairs, the loop eventually has nothing left to sample and never reaches commit/cleanup. This is not an upsert or a desired final-table count. Use once on a fresh table; for an intentional rerun, compute the remaining capacity and request no more than that many new rows. Near saturation, duplicate rejection can be very slow even when the target is reachable.

### Comments: `comments_generator()`

Requires existing posts and users even for a zero target. It performs `comment_count` inserts, generating a collision-checked 16-character alphanumeric `comment_id`, independently choosing one post and one user each time, and generating `Faker.text(max_nb_chars=300)`. With non-negative counts and valid prerequisites, a successful call inserts exactly the requested number, then commits once.

Pairs are sampled **with replacement**, so repeated comments on the same user–post pair are allowed and there is no cap at possible pairs. No author/status/visibility/follow policy is applied. Matching profiles should exist because the declared user foreign key references `profiles`. Successful repeated calls append comments.

### Comment reactions: `comment_likes_generator()`

Call `comment_likes_generator(database_file_path: str, comment_likes_count: int)` after generating comments. It loads all `comments.comment_id` values, then all account IDs from `users`, requiring both lists to be nonempty **even for a zero target**. On a fresh table with a non-negative target:

```text
comment_reaction_count = min(comment_likes_count, number_of_comments × number_of_users)
```

It loads existing `(comment_id, user_id)` pairs from `comment_likes`, rejects duplicate samples, assigns `'Like'`/`'Dislike'` independently, and commits once after inserting the capped number of new reactions. Its returned success message reports the newly inserted count. Users may react to their own comments; no account-status, post-visibility, or follow policy is applied. Matching profiles should exist because the user foreign key references `profiles`.

The example/fallback inserts `min(1000, 1000 × 100) = 1,000` comment reactions, or 1% of possible pairs. These are separate from the 1,000 post reactions and from compact-profile and top-level post reaction counts. `/api/post` exposes nested comment-reaction counts; `/api/fulluserprofile` and `/databasedetails` expose nested comment-reaction counts and matching-profile reacting-user identities. Zero/negative targets insert none when prerequisites exist. The helper uses **`database_file_path`**, not `dummy_database_file_path`.

**The same rerun warning as `post_likes()` applies:** its new-row cap does not subtract existing pairs. Requesting more new rows than remaining capacity causes indefinite duplicate rejection before commit. Prefer a fresh table, or explicitly calculate a reachable new-row target.

### Post-commit cleanup

All six record generators delete selected ID lists and call `gc.collect()` after committing/closing insertion connections. Follow generation also records the pair-set size before deleting it. Both reaction generators retain their pair sets and fetched existing-pair lists until the function exits. This is not streaming or bounded-memory generation.

Cleanup errors can return `ERROR` **after records have committed**; they do not roll back writes.

| Function | Cleanup `step` | Success `step` |
| --- | --- | --- |
| `users_generator()` | `"7"` | `"8"` |
| `followers_generation()` | `"5"` | `"6"` |
| `posts_generator()` | `"6"` | `"7"` |
| `post_likes()` | `"6"` | `"7"` |
| `comments_generator()` | `"7"` | `"8"` |
| `comment_likes_generator()` | `"6"` | `"7"` |

## Response contract and error handling

Schema/generator functions return four string-valued fields. API helpers use the same metadata keys with richer successful `message` values; the logger returns this error shape on failure but `None` on success.

| Field | Meaning |
| --- | --- |
| `status` | `'SUCCESS'` or `'ERROR'` |
| `file_name` | Logical component identifier |
| `step` | Numbered processing stage as a string |
| `message` | Success/error text; successful health/dashboard/database-details/profile/full-profile/user-posts/single-post dictionaries |

Example schema result:

```json
{
  "status": "SUCCESS",
  "file_name": "DB-Table-Create",
  "step": "11",
  "message": "Tables Created Successfully"
}
```

Example comment-generation failure:

```json
{
  "status": "ERROR",
  "file_name": "Comments-Generator",
  "step": "4",
  "message": "No Posts Found In \"posts\" Table"
}
```

These are ordinary Python result dictionaries, not serialized JSON or HTTP bodies. `app.py` maps successful home messages to `message`, health dictionaries to `system_info`, dashboard dictionaries to `records`, compact-profile and full-profile dictionaries to `user_details`, and single-post dictionaries to `post_details`. For database details, it extracts the `message["records"]` object and returns it under `records`; that object contains the `user_details` list. For user posts, it extracts the `message["records"]` list and returns it under `user_post_details`, not `records`. Errors are message-only HTTP `500`; missing/empty `userid` or `postid` values on the corresponding routes are message-only HTTP `400`. Returned logging errors are ignored.

### Diagnostics

| API helper | `file_name` | Success `step` | Handler label |
| --- | --- | --- | --- |
| `home_route_function()` | `Home-Route-Function` | `"1"` | `App:S5` |
| `health_route_function()` | `Health-Route-Function` | `"3"` | `App:S6` |
| `dashboard_route_function()` | `Dashboard-Route-Function` | `"6"` | `App:S7` |
| `database_details_route_function()` | `Database-Details-Route-Function` | `"12"` | `App:S8` |
| `profile_route_function()` | `Profile-Route-Function` | `"7"` | `App:S9` |
| `full_user_profile_route_function()` | `Full-Profile-Route-Function` | `"11"` | `App:S10` |
| `user_posts_route_function()` | `User-Posts-Route-Function` | `"5"` | `App:S11` |
| `post_route_function()` | `Post-Route-Function` | `"7"` | `App:S12` |

- Home only returns success at step `"1"`.
- Health: imports `"1"`, system information `"2"`.
- Dashboard: imports `"1"`, path `"2"`, combined account/post counts `"3"`, country/subdivision/first-name/last-name grouping `"4"`, location aggregation and display-name response construction `"5"`.
- Profile: imports `"1"`, path `"2"`, names/bio/location-code query `"3"`, positive/negative post-reaction/comment/post counts `"4"`, following/followed counts `"5"`, response construction `"6"`.
- Full profile: imports `"1"`, path `"2"`, account/profile details `"3"`, follow identities/counts `"4"`, authored posts/counts `"5"`, post-reaction identities `"6"`, joined comments `"7"`, conditional comment-reaction counts `"8"`, conditional comment-reaction identities `"9"`, response construction `"10"`.
- Database details: imports `"1"`, path `"2"`, initial user-ID query `"3"`; per-user profile `"4"`, follows `"5"`, posts/counts `"6"`, post-reaction identities `"7"`, comments `"8"`, conditional comment-reaction counts `"9"`, conditional identities `"10"`, response assembly `"11"`, success `"12"`. Unlike the other API helpers, response assembly is not wrapped in a helper-level `try` block; an assembly exception reaches the Flask handler's catch or the direct caller.
- User posts: imports `"1"`, path `"2"`, posts with reaction/comment counts `"3"`, response construction `"4"`.
- Single post: imports `"1"`, path `"2"`, post/reaction-count query `"3"`, joined comment query including comment IDs `"4"`, conditional batched comment-reaction counts `"5"`, response construction `"6"`.
- Logger: imports `"1"`, path/timestamp `"2"`, insertion `"3"`; component `Write-Server-Log`.
- Schema initializer: log creation `"3"`, social-media table creation `"4"`–`"10"` (comment reactions at `"10"`), success `"11"`; component `DB-Table-Create`.
- Comment-reaction generator: imports `"1"`, path `"2"`, comment IDs/prerequisite `"3"`, user IDs/prerequisite `"4"`, existing pairs and insertion `"5"`, cleanup `"6"`, success `"7"`; component `Comment-Likes-Generator`.

The generator prints returned errors as `ERROR - [<file_name>:<step>] - <message>` and caught script exceptions as `ERROR - [Create-Dummy-Records:S<n>] - <message>`. Its calls occupy `S6`–`S12` (comment reactions at `S12`), and final print is `S13`. It continues after errors, has no explicit failure exit, and does not restore deleted files. The two-file reset is not atomic.

Application setup/start exceptions print `App:S<n>` and attempt exit status `1`; startup is `App:S13`. Query errors occur when routes are requested, not during startup. Functions generally catch errors at numbered stages, but error paths do not consistently close connections/roll back writes. Diagnostic stages are implementation details, not stable API guarantees.

## Inspecting and validating the databases

### Read-only count and integrity checks

Run after generation and before starting Flask. This checks **both** files and refuses to create missing ones:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
tables = ("users", "profiles", "follows", "posts", "likes", "comments", "comment_likes")
with closing(sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)) as connection:
    for table in tables:
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} row(s)")
    print("Dataset integrity:", connection.execute("PRAGMA integrity_check").fetchall())
    print("Foreign-key violations:", connection.execute("PRAGMA foreign_key_check").fetchall())

log_path = Path("log/ServerLog.db").resolve()
with closing(sqlite3.connect(f"{log_path.as_uri()}?mode=ro", uri=True)) as connection:
    print("Log rows:", connection.execute("SELECT COUNT(*) FROM server_log").fetchone()[0])
    print("Log integrity:", connection.execute("PRAGMA integrity_check").fetchall())
    print("Log columns:", [row[1] for row in connection.execute("PRAGMA table_info(server_log)")])
PY
```

Compare all counts with the generation configuration. Integrity results should be `[('ok',)]` and foreign-key violations `[]`. With example/fallback counts and no overrides, a successful fresh run has 100 accounts/profiles each, up to 50 follows, 2,000 posts, 1,000 post reactions, 1,000 comments, and 1,000 comment reactions. The newly generated log table is empty before requests. Schema-only initialization inserts no rows.

Integrity checks do not prove that all intended rows were generated or that an older schema was migrated. Inspect definitions/columns too; the log check prints names for comparison with [Recorded metadata](#recorded-metadata).

### Optional SQLite CLI inspection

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

`table_xinfo` includes stored generated columns, unlike `table_info`. A separate shell's foreign-key setting does not enable enforcement on application connections.

### Queries for the current schema

**Accounts and profiles** (a smaller, explicitly ordered projection than `/databasedetails`):

```sql
SELECT u.user_id, u.user_email, p.user_name, p.user_birth_date,
       p.user_city, p.user_city_code, p.user_country, p.user_country_code,
       u.user_is_verified, u.user_account_status
FROM users AS u
JOIN profiles AS p ON p.user_id = u.user_id
ORDER BY u.id;
```

**Posts with author usernames and separate positive/negative reaction counts:**

```sql
SELECT p.post_id, pr.user_name AS author_name, p.post_title, p.post_visibility,
       SUM(CASE WHEN l.like_status = 'Like' THEN 1 ELSE 0 END) AS like_count,
       SUM(CASE WHEN l.like_status = 'Dislike' THEN 1 ELSE 0 END) AS dislike_count
FROM posts AS p
JOIN profiles AS pr ON pr.user_id = p.user_id
LEFT JOIN likes AS l ON l.post_id = p.post_id
GROUP BY p.post_id, pr.user_name, p.post_title, p.post_visibility, p.row_created_at
ORDER BY p.row_created_at DESC
LIMIT 100;
```

**Follower/following counts:**

```sql
SELECT u.user_id, p.user_name,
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
SELECT c.id AS row_id, c.comment_id, c.post_id, p.post_title,
       pr.user_name AS commenter_name, c.comment_content, c.row_created_at
FROM comments AS c
JOIN posts AS p ON p.post_id = c.post_id
JOIN profiles AS pr ON pr.user_id = c.user_id
ORDER BY c.row_created_at DESC
LIMIT 100;
```

**Comment reactions with separate positive/negative counts:**

```sql
SELECT c.comment_id, c.post_id, c.comment_content,
       SUM(CASE WHEN cl.like_status = 'Like' THEN 1 ELSE 0 END) AS like_count,
       SUM(CASE WHEN cl.like_status = 'Dislike' THEN 1 ELSE 0 END) AS dislike_count
FROM comments AS c
LEFT JOIN comment_likes AS cl ON cl.comment_id = c.comment_id
GROUP BY c.comment_id, c.post_id, c.comment_content, c.row_created_at
ORDER BY c.row_created_at DESC
LIMIT 100;
```

These are inspection queries, not authorization-aware feeds. The `comments.id` integer row key is different from the 16-character `comments.comment_id` used by `comment_likes` and the single-post helper's internal comment-reaction query. Neither ID is returned in HTTP responses.

### Custom JSON export

No HTTP endpoint supports field selection or file exports. For custom account fields, other tables, explicit ordering, or pagination, query SQLite and serialize with the standard library. This read-only command prints a three-field projection without exposing password hashes:

```bash
uv run --locked python - <<'PY'
from contextlib import closing
import json
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
with closing(sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)) as connection:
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
| A support script produces no output | It defines a function only. Import/call it, or run the standalone generator for the full pipeline. |
| Generation finishes but no server is listening | Expected: validate output/databases, then start `uv run --locked app.py`. |
| Errors precede the final success line, or the generator exits normally despite failures | It continues after errors and prints the final line unconditionally. Check every stage and database counts; use the separate-dataset example to stop on failure. |
| Generation is slow | Argon2, post text, and large reaction/comment targets are expensive. Override all six counts for a small trial; an older `.env` may retain larger values. |
| An old `LIKES_COUNT` setting has no effect | Rename it to `POST_LIKES_COUNT` and add `COMMENT_LIKES_COUNT`. Only the six current configuration names are read. |
| Accounts commit before a profile error | The two phases commit separately. Older schemas or reruns can fail profiles after account success; inspect both tables and avoid blindly rerunning. |
| Cleanup returns `ERROR` but records exist | Cleanup occurs after commit. Inspect counts before rerunning non-idempotent generators. |
| Changing counts on `app.py` has no effect | Only the generator parses/uses generation counts; the server does not generate data. Flask may load dotenv files implicitly, but those counts still do not affect serving. |
| `/` has no system information | Expected: `/` is welcome-only. Request `/health`. |
| `/health` returns HTTP `500` | Inspect `Health-Route-Function` diagnostics; check `psutil`, platform support, permissions, and access to memory/root-filesystem metrics. Temperature sensors are not queried. |
| `/health` lacks `cpu_temp` | Expected: it returns nine host-information fields and no CPU-temperature reading. |
| Health free values differ from OS available/free readings | The code uses `total - used` for both memory/storage, not available/free fields. Storage describes `/` only. |
| `/database`, `/api/fullprofile`, `/api/users`, or `/api/posts` returns HTTP `404` | These routes are not registered. Use `/dashboard` for account/post/location statistics, `/databasedetails` for all accounts with full details, `/api/fulluserprofile?userid=<id>` for one detailed account/follow/authored-content view, `/api/userposts?userid=<id>` for posts by a user, `/api/post?postid=<id>` for one post, and SQLite for seven-table counts. |
| `/databasedetails` is slow or returns a large response | It expands every account using seven connections per user after the initial ID query. Parameters do not limit/filter it. Prefer a single-user route or an explicitly limited SQLite query. |
| `/databasedetails` returns HTTP `500` | Step `"3"` reads users, `"4"`–`"10"` perform per-user profile/follow/post/comment/reaction queries. One failed user aborts the whole result. Check the current schema and SQLite parameter limits. |
| `/databasedetails` returns an empty user list | An existing empty `users` table yields `{"records": {"user_details": []}}` without checking other tables. This is not a readiness check. |
| `/dashboard` omits follow/reaction/comment totals | Expected: its `records` contain only `user_counts`, `post_counts`, and `country_users`, with nested `city_users` containing counts and `user_names`. Use read-only SQLite checks for other tables. |
| Country totals differ from the dashboard account total | Grouping counts profiles; top-level `user_counts` counts accounts independently. Check partial generation, missing profiles, or orphaned data. |
| `/dashboard` returns HTTP `500` | Inspect `Dashboard-Route-Function`: step `"3"` queries users/posts together; `"4"` groups profiles by country/subdivision and first/last names; `"5"` combines locations and builds name lists. Check file/schema/permissions, including profile name and location columns. |
| Dashboard city counts are nested or geographically inconsistent | Each country's `city_users` holds subdivision-code groups. The generator samples subdivisions independently of countries; the names do not guarantee actual cities. |
| Dashboard names repeat or differ from generated usernames | `user_names` contains title-cased first/last display names, one per counted profile, not unique usernames or user IDs. Duplicate names are retained; each subdivision count equals its list length. |
| Dashboard fallback locations are combined | Python merges normalized country/subdivision-code pairs after SQL grouping. Empty/SQL `NULL` codes become `'Unknown'`; counts and names for the same normalized pair share one subdivision entry. |
| Dashboard names cannot be hidden with `fields` or limited with `records` | Both parameters are ignored. The full location/name listing is returned without authentication; use an explicit SQLite projection if you need counts only. |
| `/api/userposts` returns HTTP `400` | Supply exact `userid` with a nonempty value; there is no `records` validation. |
| `/api/userposts` returns HTTP `500` | Step `"3"` queries posts/likes/comments; `"4"` builds the response. Those three tables must exist; users/profiles and `comments.comment_id` are not queried. |
| `/api/userposts` is empty while posts exist | It filters by the stored author ID; that user may have no posts, or the ID may be from an older run. An unmatched author normally returns HTTP `200` with an empty list. |
| `records` or `fields` has no effect | No current route implements limits or field selection. User-post results contain all matching posts with five fields under `user_post_details`; single-post results have five fields under `post_details`; compact profiles wrap eleven fields in `user_details`; full profiles wrap all three nested sections in `user_details`. |
| User-post reaction counts differ from profile `like_counts`/`dislike_counts` | User-post counts measure reactions received by each post. Profile counts measure post reactions made by the user, split into positive and negative statuses. Neither counts comment reactions. |
| `/api/post` returns HTTP `400` | Supply exact `postid` with a nonempty value; `post_id` is the Python argument, not the HTTP parameter. |
| `/api/post` returns HTTP `200` with `'Unknown'` title/body | No post may match, or stored values may be empty/defaulted. Use a current `post_id`; unmatched IDs do not return HTTP `404`. |
| `/api/post` returns HTTP `500` | Step `"3"` queries posts/likes; `"4"` queries comments/profiles, including `comment_id`; `"5"` queries `comment_likes` only when joined comments have non-NULL IDs. Check those tables/columns and SQLite's parameter limit for large comment lists. Users/follows are not queried. |
| Comment-list length differs from user-post `comment_counts` | Single-post comments require matching commenter profiles; user-post counts include all matching comment rows. There is no shared snapshot across separate requests. |
| Post responses omit author/IDs/visibility/timestamps | Expected. User-post results contain title/body and three counts; single-post results contain title/body, two post-reaction counts, and comments with display names/content/reaction counts. Query SQLite for IDs and other fields. |
| Profile lookup returns HTTP `400` | Supply exact `userid` with a nonempty value; `user_id` is the Python argument, not the HTTP parameter. |
| Profile lookup returns HTTP `200` with `'Unknown'` fields | No joined profile may match, or stored fields may be empty/defaulted. Check the current ID; regeneration changes IDs. Counts are queried independently. |
| Profile response lacks `records` or activity ID lists | Expected: it wraps eleven fields, including bio and six counts, in `user_details`. It does not return ID lists. Restart after source changes because the reloader is disabled. |
| Profile counts do not match reactions/comments received | They count post reactions/comments made **by** the user; positive and negative reactions are separate. `following_counts` counts accounts they follow, not followers. |
| Profile following/followed counts differ | `following_counts` counts rows where the user is the follower; `followed_counts` counts rows where they are the followed account. Both query `follows` directly without joining other profiles. |
| `/api/profile` returns HTTP `500` | Step `"3"` needs users/profiles, bio, and code columns; `"4"` counts likes/comments/posts; `"5"` counts follows in both directions; `"6"` builds the response. The original six tables must exist; `comments.comment_id` is not queried. |
| `/api/fulluserprofile` returns HTTP `400` | Supply exact `userid` with a nonempty value, just as for `/api/profile`. |
| `/api/fulluserprofile` returns HTTP `200` with default profile fields and empty lists | No `users JOIN profiles` row may match. All other queries still run; follow/post counts can be nonzero while the unmatched branch suppresses their detail lists. |
| `/api/fulluserprofile` returns HTTP `500` | Step `"3"` queries account/profile columns, `"4"` follows/profiles, `"5"` posts/likes/comments, `"6"` reaction profiles, `"7"` commenter profiles, and `"8"`/`"9"` conditionally query comment reactions. Check all current columns and SQLite's bound-parameter limit. |
| Full-profile count and identity-list lengths differ | Reaction counts include rows without reacting-user profiles; identity lists require matching profiles. Comment counts use distinct non-NULL comment IDs, while listed comments require commenter profiles. The unmatched account/profile branch suppresses all detail lists. |
| Full-profile keys differ from compact-profile/post keys | Expected: full-profile follows use singular `following_count`/`followed_count`, post counts use `post_like_counts`/`post_dislike_counts`, and the nested comment list is `post_comments_details.post_comment_details.post_comment`. |
| Full profiles expose private posts and user identities | Expected current behavior, not an authorization guarantee. The route exposes account/follow/reaction identities and all authored posts without authentication or visibility filtering. |
| Direct post/profile/full-profile/user-posts calls reject arguments | Use `database_file_path`; single-post calls require `post_id`, profile/full-profile/user-posts calls require `user_id`. The old `records_limit` argument is not accepted. |
| Flask starts despite missing tables | Startup does not validate databases. Welcome/health can work while data routes fail and logging is ignored. |
| `flask --app app run` cannot find an application | Flask is created only in the main block. Use `uv run --locked app.py`; no importable WSGI object is provided. |
| Port 5000 is already in use | Stop the conflicting service or change the explicit port in `app.py`; there is no project port flag/environment setting. |
| Imports fail or startup reports `App:S2` | Run from the repository root and use the exact current module/function names in the reference. Removed helpers have no aliases. |
| `--help`/`--dry-run` runs the workflow | Neither script interprets flags. Generator execution remains destructive. |
| `from createdummyrecords import create_dummy_records` fails | No such function exists. Execute the script or call support functions with separate paths. |
| `db_table_create()` lacks a log path argument | Supply both database paths and create both parent directories. |
| Requests succeed but logs are missing | Handlers ignore returned logging errors. Check current log columns, permissions, time-zone data, and locks; default `404`/`405`/`OPTIONS` are not logged. |
| Log writes stop after `HEAD` or another insertion error | The method check rejects `HEAD`, and incomplete cleanup can leave a lock. Restart the server process to release its connections without regenerating. |
| `write_server_log()` returns `None` | Expected success; a non-`None` result is an error dictionary. All nine arguments are required. |
| Logging reports missing header/size columns | Back up and migrate only missing columns; restarting/server initialization does not upgrade schemas. |
| Logged headers are strings or sizes differ from character count | Decode JSON text; size is serialized body bytes, excluding headers. |
| Old data/logs disappear | Generator reset unlinks both fixed files. Restore backups if available; server restarts alone preserve them. |
| Posts/reactions/comments are empty | Check prerequisites, counts, and earlier errors; startup inserts nothing. Zero post targets leave reaction/comment prerequisites unmet. |
| Fewer reactions than requested | Fresh-table positive targets cap at users × posts or users × comments respectively; zero/negative targets insert none when prerequisites exist. Check both reaction counts separately and inspect errors. |
| `No Comments Found In "comments" Table` with zero comment reactions | The comment-reaction generator checks for comments before checking the target. Generate at least one comment or use support functions to omit that stage. |
| A reaction-generator rerun never completes | Existing pairs are loaded, but the cap still targets new rows without subtracting them. If the target exceeds unused capacity, duplicate rejection cannot finish. Stop the run and use a fresh table or an explicitly reachable new-row target; neither generator commits until its loop finishes. |
| Fewer follows than requested | Count is an attempt budget; duplicate samples consume attempts without retries. |
| Follow selection cannot choose from an empty sequence | No accounts exist. Generate accounts first; zero follows does not bypass other full-pipeline prerequisites. |
| Direct reruns fail uniqueness checks | Accounts re-create all profiles and follows ignore existing pairs. Reaction generators load existing pairs but can loop indefinitely if the requested new rows exceed remaining capacity. Use a fresh separate database. |
| `database is locked` follows a failed write | Error paths do not guarantee rollback/close. Release other users or use a fresh process/isolated dataset; server startup does not repair failed generation. |
| Cannot insert into `user_name`/`user_birth_date` | They are generated columns. Omit them and supply source columns instead. |
| Missing profile code/birth-date columns or old verification checks | `CREATE TABLE IF NOT EXISTS` is not migration. Use fresh paths or back up and migrate stored data/schema separately. |
| `no such column: comment_id` | The old `comments` schema lacks the new unique ID column. Initialization does not add/backfill it; use a fresh separate database or back up and explicitly migrate existing comments and references. |
| Comment reactions are absent from compact-profile/user-post counts | Expected: `/api/post` returns `comment_like_counts`/`comment_dislike_counts` per joined comment; `/api/fulluserprofile` and `/databasedetails` return `post_comment_like_counts`/`post_comment_dislike_counts` plus reaction identities on authored-post comments. Post-reaction counts and all compact-profile/user-post reaction counts use `likes`, not `comment_likes`. |
| Single-post comments have zero reaction counts | No matching `comment_likes` rows with the exact `Like`/`Dislike` statuses may exist; SQL `NULL` comment IDs also get zero counts. Check comment IDs and generation output through SQLite. |
| `city_code` describes a state or conflicts with country | Expected independent subdivision sampling, not a city directory or coherent address. |
| All four stored location fields are `'Unknown'` | All 100 location attempts failed/yielded empty or `'Unknown'` values; the generator uses a fallback, not a stage failure. |
| Timestamp/identifier/status constraints fail | Supply required timestamps, 16-character IDs, and exact case-sensitive reaction statuses. |
| `unable to open database file` | Check parent directories and permissions for both files. Run `mkdir -p database log`; initializer step `"3"` concerns the log database. |
| Invalid integer configuration | It prints `S4` but still attempts resets. Fix values and preserve needed files before rerunning. |
| Missing dependency | Run `uv sync --locked` and execute through `uv run`. A missing `pycountry` import is a user-generator stage error, not a per-profile location fallback. |
| `k6` is unavailable or the JavaScript test fails under Node.js | Install the separate k6 executable and run `k6 run ServerAPITesting/ServerAPITesting.js` against an already-running trusted local server. `uv sync` does not install k6, and its `k6/http` imports are not ordinary Node.js imports. |
| k6 checks pass with unmatched IDs or HTTP `400`/`500` responses | The status check accepts `200`, `400`, and `500` and does not validate JSON or identifier matches. Replace the hard-coded IDs for the current dataset and inspect response bodies and HTTP-failure metrics separately. |
| Python/SQLite requirements fail | Install Python 3.15 and check linked SQLite is at least 3.31.0. |
| `ZoneInfoNotFoundError` for `Asia/Kolkata` | Supply system/Python time-zone data; both generation and logging need it. Missing data can silently prevent logs. |

## Security, performance, and operational considerations

### Security and data handling

- **Development data only:** fictional profiles and hashes of public user IDs are not production credentials.
- **No authentication/authorization:** dashboard counts and profile display names grouped by stored location, compact-profile summaries, full-profile account emails/birth dates/addresses/statuses/user IDs, follow/reaction identities, and post/comment content are visible to callers. `/dashboard` is not anonymous statistics, and query parameters cannot hide its names. `/databasedetails` exposes full details for all accounts in one request. Suspended/deleted accounts and private/followers-only posts are not filtered. Full-profile verification/status fields are returned metadata, not access controls.
- **Host information is exposed:** `/health` reveals OS, architecture, logical CPU count, memory, and storage data without authentication.
- **Sensitive logs:** headers/parameters/IPs are plaintext and unredacted, potentially including tokens/cookies. Keep secrets out of requests and manage access/retention.
- **Development server only:** debug mode and binding to all interfaces are unsafe for untrusted/production exposure.
- **Local files are not encrypted:** Git ignore rules do not protect against local access/disclosure. Database files and backups are not ignored by the current `.gitignore`, so review staged files to avoid publishing datasets or sensitive request logs accidentally.
- **Foreign keys are not enabled:** integrations needing enforcement must enable them on every relevant connection, not just a separate shell.
- **Bound values are not content sanitization:** inserts/lookups use parameters, but generated text still requires appropriate handling by downstream renderers.

### Performance and reproducibility

- **Reaction density:** fresh-table targets `min(Lp, U × P)` for posts and `min(Lc, U × C)` for comments scale multiplicatively for full matrices. Duplicate rejection stores existing and new pairs in memory; collecting all `N` possible pairs on a fresh table takes approximately `N log N` samples in expectation. Reruns whose new-row targets exceed unused capacity loop indefinitely.
- **Argon2 cost:** each account hash configures roughly 64 MiB of working memory plus time/parallelism costs.
- **Follow overhead:** each attempt rebuilds a non-self candidate list proportional to user count; duplicates do not guarantee an exact target.
- **Comment/post volume:** one insert per requested row, plus multi-paragraph Faker generation for posts; generation is not streamed in bounded memory.
- **Location overhead:** up to 100 attempts per profile, repeatedly rebuilding the full subdivision list after successful country lookups, without geographic filtering.
- **On-demand queries:** dashboard uses two independent connections, compact profile three, full profile seven, user-post lookup one, and single-post lookup one or two depending on joined comment IDs. There is no cache or explicit shared read transaction spanning separate SELECTs. Country/subdivision/name grouping and user activity/follow counts can scan large tables; there are no dedicated indexes on `likes.user_id` or `comments.user_id`.
- **Dashboard name expansion:** SQL fetches grouped profile names, then Python builds a `user_names` list with one entry per counted profile. This adds memory and response bytes proportional to profile count, even when many profiles share a location or name. There is no name deduplication, pagination, or counts-only mode.
- **Payloads are uncapped:** user-post lookup returns every post by the supplied author; single-post lookup returns every comment with a matching commenter profile, including comment-reaction counts. There is no pagination, explicit ordering, or field selection. User-post lookup runs three correlated count subqueries per post; single-post lookup runs two post-reaction count subqueries, a comment query, and an optional batched comment-reaction query. The batch uses one SQLite parameter per comment ID and is not chunked, so large lists can exceed the connection's variable limit. Profile returns a fixed eleven-field object without ID lists.
- **Full-profile expansion:** all authored posts, joined comments, and reacting-user identity lists are returned together. The post-count query joins reactions and comments before distinct aggregation, which can create large intermediate results; Python repeatedly filters fetched reaction/comment lists for individual posts/comments. Both comment-reaction batches use one parameter per joined non-NULL comment ID without chunking. Use compact-profile/user-post/single-post routes when their smaller response contracts meet your needs.
- **Database-wide expansion:** `/databasedetails` repeats the full-profile query/assembly workload for each account, using `1 + 7 × U` connections on a successful request for `U` accounts. It builds the entire user list and nested content in memory; ignored query parameters cannot bound the work, and a failure prevents a partial response.
- **Health is collected on demand:** every `/health` request queries host metrics, without temperature-sensor calls.
- **Synchronous logging adds latency/storage:** each handled response waits for a separate insert/commit attempt. Failed writes can retain locks or wait for SQLite's lock timeout; returned errors are ignored, so this is not a durable audit trail.
- **No reproducible seed interface:** `secrets`, Faker content, timestamps, and random salts vary; seeding Faker alone cannot reproduce a full dataset.
- **No coordinated transaction/resume:** stages commit independently; direct reruns are not uniformly safe, and standalone reruns attempt destructive replacement. No migration, automatic failed-stage retry, or pipeline rollback is implemented.

## API load-testing reference

[ServerAPITesting/ServerAPITesting.js](ServerAPITesting/ServerAPITesting.js) is an optional **Grafana k6** script. Start the API against validated databases first, then run this from the repository root in another terminal:

```bash
k6 run ServerAPITesting/ServerAPITesting.js
```

The script does not install dependencies, generate data, initialize schemas, or start Flask. It sends real requests, so handled responses append to `log/ServerLog.db`. Back up logs you need or run against a separate copy of the project and its databases. Do not run destructive generation concurrently with the test.

### Retained test configuration

| Setting | Value in the script |
| --- | --- |
| Base URL | Hard-coded `http://127.0.0.1:5000` |
| Duration / virtual users | `1m` / `1` |
| Static requests per iteration | `/`, `/health`, `/dashboard`, `/databasedetails` |
| User requests per iteration | Ten hard-coded user IDs × profile, full-profile, and user-post routes: 30 requests |
| Post requests per iteration | Ten hard-coded post IDs: 10 requests |
| Total per iteration | **44 request cases across eight route paths**, sent sequentially, followed by `sleep(1)` |
| Aggregate latency threshold | `http_req_duration: ['p(95)<500']` — 95th-percentile request duration below 500 ms |
| Aggregate HTTP-failure threshold | `http_req_failed: ['rate<0.1']` — failure fraction below `0.1`, meaning **10%**, not 0.1% |
| Per-response checks | Status is `200`, `400`, or `500`; request duration is below 500 ms |

User/post IDs belong to a particular dataset and are not discovered dynamically. Before using the test with regenerated data, replace `userIds` and `postIds` in your own copy using [user-ID](#obtain-a-user-id) and [post-ID](#obtain-a-post-id) queries. The base URL and these arrays are defined in the JavaScript source, not project environment variables.

**This is a load/smoke test, not an API correctness suite.** It does not inspect JSON bodies, field names, counts, nested identities, missing-parameter behavior, or whether IDs matched records. Its status check explicitly accepts HTTP `400`/`500`; unmatched IDs can also return HTTP `200` placeholders or empty lists. k6's `http_req_failed` metric is separate from that status check and, by default, treats HTTP `400`/`500` as failures. No threshold is defined on the `checks` metric, so failed checks alone do not make the run fail; the two configured aggregate thresholds determine threshold failure.

### Historical report and interpretation

[ServerAPITesting/APITestResult.txt](ServerAPITesting/APITestResult.txt) is a saved report, **not a fresh verification result or a performance guarantee**. It records 924 requests over 21 iterations, aggregate p95 latency of 36.76 ms, zero observed HTTP failures, and 18 failed latency checks on `/databasedetails` out of 21 calls. These observations are specific to that run and its dataset/machine. An aggregate latency threshold can pass even while a relatively infrequent, expensive route exceeds 500 ms.

The report's HTTP-failure threshold label has been corrected to **`rate < 10 %`**, matching the script's `rate<0.1`: k6 expresses this threshold as a fraction, not a percentage. The recorded test results are unchanged. Read the JavaScript configuration as authoritative. The report's suggested threshold/pagination changes are historical recommendations, not implemented features or planned work for this closed project. The script does not automatically rewrite the report or saved JSON responses.

## Manual verification reference

The closed project has no committed automated unit/integration test suite or configured CI workflow. The retained k6 script covers request load and limited status/latency checks only. The following manual checks cover data and response correctness for anyone inspecting or reusing the final code; they do not imply ongoing maintenance. For a smoke test that preserves application data:

1. Generate the [separate sample dataset](#alternative-separate-programmatic-dataset).
2. Run read-only count, integrity, foreign-key, and schema inspections with the sample paths.
3. Call `dashboard_route_function(dummy_database_file_path=...)` and compare `user_counts`, `post_counts`, and country/subdivision groups with SQL. Check every country's `user_counts` equals its nested `city_users` sum and each subdivision's `user_counts` equals `len(user_names)`. Compare names as multisets of title-cased first/last names, not unique usernames or ordered lists; retain duplicates. With the five-profile sample, subdivision counts and name-list lengths sum to five. Use a separate fixture for repeated names, empty/SQL `NULL` name parts, and raw location codes that merge after the `'Unknown'` fallback.
4. Call `user_posts_route_function(database_file_path=..., user_id=...)`; compare `message["records"]` with that user's post titles/bodies and separate positive/negative reaction and comment counts. Each record must have exactly five fields and no IDs. With the sample dataset, lists across all five users contain three posts in total; an individual user may have none.
5. Call `post_route_function(database_file_path=..., post_id=...)`; compare its **five exact keys**, positive/negative post counts, and joined `post_comments` with SQL. Each comment has four fields, including separate reaction counts from `comment_likes`. Check an unmatched ID's placeholders and an empty string; only the HTTP route rejects an empty ID. The HTTP response wraps the helper's `message` in `post_details`.
6. Call `profile_route_function(database_file_path=..., user_id=...)`; compare its **eleven exact keys**, five strings (including bio), and six counts with SQL. Check positive/negative post reactions, both follow directions, and an unmatched ID/empty string; only the HTTP route rejects an empty ID. Its helper `message` is unwrapped; the HTTP response wraps it in `user_details`.
7. Call `full_user_profile_route_function(database_file_path=..., user_id=...)`; verify all three sections, fourteen account/profile fields (including Boolean verification), both follow counts/identity lists, eight fields per post, and six fields per comment. Compare post-reaction counts with `likes`, distinct post-comment counts with `comments.comment_id`, and comment-reaction counts/identities with `comment_likes` and profiles. Check current/unmatched/empty IDs and remember that post/comment IDs are omitted. Its HTTP response wraps `message` in `user_details`, not `user_profile_details` alone.
8. Call `home_route_function()` for the welcome string and `health_route_function()` for nine host-information fields without `cpu_temp`. Check memory/storage differences against their total/used values.
9. Write illustrative logs using the sample log path, check the logger returns `None`, decode headers, and compare body-byte size.
10. Inspect all 8 unique comment IDs and 12 comment reactions in the sample dataset. Confirm no duplicate `(comment_id, user_id)` pairs, valid statuses, and matching referenced comments/profiles. Post/compact-profile/user-post reaction counts must remain based on `likes`; single-post and full-profile comments use `comment_likes`.
11. Call `database_details_route_function(database_file_path=...)`; verify `message["records"]["user_details"]` contains five entries for the five sample accounts and each matches a direct full-user-profile call, without assuming order. Check the empty-users result against a separate fresh schema. HTTP exposes the list at `records.user_details`, not top-level `user_details`.

Direct API helpers do not log requests; `app.py` handlers do. For HTTP checks against the validated application databases, verify all eight success shapes; missing/empty/unmatched `userid` and `postid`; ignored extra query parameters (including `records=abc`); and corresponding log rows. Dashboard checks must cover `records.country_users[].city_users[].user_names`, repeated-name/count consistency, and the fact that extra parameters do not hide names or restrict locations. Full-user-profile HTTP checks must cover its three nested sections, Boolean verification, and follow/post/comment reaction identities. Database-details checks must cover its `records.user_details` list and ignored filtering/limit parameters. Unregistered routes, including `/api/fullprofile` and `/api/posts`, should return `404`, not a record list.

Use `PRAGMA table_xinfo(profiles)` for generated columns and codes, `PRAGMA table_info(users)` for verification text/defaults, and `PRAGMA table_info(comments)`/`PRAGMA table_info(comment_likes)` for comment IDs/reactions. Small random samples need not include every account/reaction status. Compare returned post/comment/follow/reaction collections without assuming order; no order is guaranteed. Compact-profile/user-post/single-post responses omit identity lists; full profiles include followed/following/reacting-user identities but still omit post/comment IDs. Do not require country and subdivision codes to agree geographically. Schema defaults apply to omitted columns, not explicit empty strings/SQL `NULL`; generator/API fallbacks are separate behaviors.

This is the final README for the closed project. It documents the retained implementation and its limitations; its examples do not add migration, access control, validation, or failure-handling features, and no follow-up work is promised.

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for terms, copyright notice, warranty disclaimer, and limitation of liability.

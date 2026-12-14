# Social Media Data Generation

**A Python and SQLite foundation for synthetic social-media datasets, relational modeling, and JSON query helpers.**

The project combines a relational social-media schema with modules for generating fictional user profiles, posts, author assignments, and reactions. It is intended as a development and experimentation tool for working with social-media-shaped data without relying on a live platform or real user records.

**Project version:** `0.1.0` · **Python requirement:** `>=3.15` · **Storage:** SQLite · **Dependency management:** uv · **License:** [MIT](LICENSE)

> [!IMPORTANT]
> **Current implementation status:** the repository is in a schema transition. Running `main.py` creates an empty database with six tables. The data-generation calls are commented out, and the generators and query helpers still target an older schema. This README distinguishes the working initialization path from those legacy modules; it does not imply that a complete dataset is currently generated out of the box.

> [!WARNING]
> **Running `main.py` deletes the existing `database/DummySocialMedia.db` before recreating it.** Back up any data you need to retain before running the entry point.

## Contents

- [Overview and implementation status](#overview-and-implementation-status)
- [Architecture and repository structure](#architecture-and-repository-structure)
- [Requirements and technology stack](#requirements-and-technology-stack)
- [Installation and quick start](#installation-and-quick-start)
- [Configuration](#configuration)
- [Database schema](#database-schema)
- [Data-generation modules](#data-generation-modules)
- [Query helpers](#query-helpers)
- [Response contract and error handling](#response-contract-and-error-handling)
- [Inspecting and validating the database](#inspecting-and-validating-the-database)
- [Troubleshooting](#troubleshooting)
- [Security, performance, and operational considerations](#security-performance-and-operational-considerations)
- [Development notes](#development-notes)
- [License](#license)

## Overview and implementation status

The codebase has three main responsibilities:

1. **Schema initialization:** create tables for accounts, profiles, follows, posts, reactions, and comments.
2. **Synthetic data generation:** generate fictional profile and post content, associate posts with users, and populate reaction relationships.
3. **Data retrieval:** read selected database records and return JSON-encoded results through ordinary Python functions.

Their integration status differs in the current source:

| Component | Current behavior | Availability |
| --- | --- | --- |
| Database initialization | Creates `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` | Active in `main.py` |
| Profile generation | Generates fictional identity and address data with password hashes | Implemented against a legacy `profiles` layout; invocation disabled |
| Post generation | Generates titles and multi-paragraph bodies | Requires legacy `post_details`; invocation disabled |
| Author mapping | Assigns each post to a randomly selected profile | Requires legacy `post_details` and `post_to_user_map`; invocation disabled |
| Reaction generation | Generates one reaction for every user–post pair | Requires legacy `post_details` and `post_like_map`; invocation disabled |
| Query helpers | Return user, post, and reaction data as JSON strings | Importable functions; incompatible with the newly initialized schema |
| Follow and comment generation | Tables exist in the current schema | No generators implemented |
| HTTP service | No web framework, routes, or server entry point | Not implemented |

The immediately usable output is therefore a **local SQLite schema**, not a populated dataset or a running REST API.

## Architecture and repository structure

### Active initialization flow

```mermaid
flowchart TD
    A[Run main.py from the repository root] --> B[Load .env and parse record counts]
    B --> C[Create the database directory]
    C --> D[Delete DummySocialMedia.db if it exists]
    D --> E[Call db_table_create]
    E --> F[Create six tables in SQLite]
    F --> G[Print the schema-creation result]
```

The four generator invocations following schema creation in `main.py` are commented out. The query helpers are not called by the entry point.

### Repository layout

```text
Social-Media-Data-Generation/
├── main.py                         # Entry point: reset the database and create tables
├── dummydatageneration/
│   ├── dbtablecreate.py             # Current six-table SQLite schema
│   ├── dummyusersgenerator.py       # Legacy profile-data generator
│   ├── randompostgenerator.py       # Legacy post-content generator
│   ├── posttousermapping.py         # Legacy post-author relationship generator
│   └── postlikemap.py               # Legacy exhaustive reaction generator
├── apibackend/
│   ├── usersapiendpoint.py          # Legacy profile query helper
│   ├── postsapiendpoint.py          # Legacy posts and engagement query helper
│   └── reactionsapiendpoint.py      # Legacy reaction-user query helper
├── database/
│   └── DummySocialMedia.db          # Runtime database; directory ignored by Git
├── .env.example                    # Example generation counts
├── .python-version                 # Python interpreter selection: 3.15
├── pyproject.toml                  # Project metadata and direct dependencies
├── uv.lock                         # Locked dependency resolution
├── sample.txt                      # Standalone Argon2 hashing/verification notes
├── LICENSE                         # MIT License and copyright notice
└── README.md
```

`.env`, `.venv/`, Python bytecode, and the `database/` directory are excluded from version control by `.gitignore`. `sample.txt` is reference material, not part of the application execution flow.

### Function reference

All public functions below return `dict[str, str]` using the [shared response contract](#response-contract-and-error-handling).

| Module | Function signature | Responsibility |
| --- | --- | --- |
| `dummydatageneration.dbtablecreate` | `db_table_create(database_file_path: str)` | Create the current schema |
| `dummydatageneration.dummyusersgenerator` | `dummy_users_generator(database_file_path: str, user_count: int)` | Insert legacy profile records |
| `dummydatageneration.randompostgenerator` | `random_post_generator(database_file_path: str, post_count: int)` | Insert legacy post records |
| `dummydatageneration.posttousermapping` | `post_to_user_mapping(database_file_path: str)` | Insert legacy author mappings |
| `dummydatageneration.postlikemap` | `post_like_map(database_file_path: str)` | Insert legacy user–post reactions |
| `apibackend.usersapiendpoint` | `users_api_endpoint(database_file_path: str)` | Retrieve up to 100 random legacy profiles |
| `apibackend.postsapiendpoint` | `posts_api_endpoint(database_file_path: str)` | Retrieve up to 100 random legacy posts with engagement details |
| `apibackend.reactionsapiendpoint` | `reactions_api_endpoint(database_file_path: str, post_id: str, reaction_status: str)` | Retrieve names of users with a selected legacy reaction |

## Requirements and technology stack

### Runtime requirements

- **Python 3.15 or newer**, as declared in `pyproject.toml`. `.python-version` selects the `3.15` interpreter series.
- **uv** for the recommended dependency installation and execution workflow.
- A Python build with **SQLite support**. The schema uses stored generated columns, requiring SQLite **3.31.0 or newer**.
- Write access to the working directory for database creation and replacement.
- IANA time-zone data for `Asia/Kolkata` when using the legacy generators. Some systems need an additional system time-zone package or the Python `tzdata` package.

SQLite is accessed through Python's standard-library `sqlite3` module; no separate database server is required. The SQLite command-line tool is optional.

### Direct dependencies

| Dependency | Declared requirement | Version in `uv.lock` | Role |
| --- | --- | --- | --- |
| `argon2-cffi` | `>=25.1.0` | `25.1.0` | Password hashing in the legacy user generator |
| `faker` | `>=40.69.0` | `40.69.0` | Fictional names, addresses, ages, and post text |
| `python-dotenv` | `>=1.2.4` | `1.2.4` | Load configuration from `.env` |

Standard-library modules provide filesystem access, SQLite connections, JSON serialization, cryptographically strong random selection, timestamps, time-zone conversion, and garbage collection.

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

### 2. Configure the environment

**If `.env` does not already exist**, copy the example file:

```bash
cp .env.example .env
```

Its settings are:

```dotenv
USER_COUNT=10
POST_COUNT=100
```

These counts are parsed by `main.py`, but they do not populate any records while the generator calls remain disabled.

### 3. Preserve an existing database if needed

If `database/DummySocialMedia.db` already exists and contains data you want to keep, copy it before running the entry point. For example, with database connections closed and a backup filename that does not already exist:

```bash
cp database/DummySocialMedia.db database/DummySocialMedia.backup.db
```

Do not run this copy command when there is no existing database. Backups inside `database/` are also ignored by Git.

### 4. Initialize the database

> **Destructive operation:** this command replaces `database/DummySocialMedia.db` if it exists.

```bash
uv run main.py
```

For a first run, the normal output is:

```text
SUCCESS - Table Created Successfully
```

If a database already existed, an additional message reports its removal:

```text
SUCCESS - Existing Database File Removed: <repository-root>/database/DummySocialMedia.db
SUCCESS - Table Created Successfully
```

The resulting database contains six empty application tables. See [Inspecting and validating the database](#inspecting-and-validating-the-database) for read-only checks.

### Alternative: initialize a separate database programmatically

Unlike `main.py`, `db_table_create()` does **not** delete an existing database. The caller must create the parent directory first.

```python
from pathlib import Path

from dummydatageneration.dbtablecreate import db_table_create

database_path = Path("database/schema_preview.db")
database_path.parent.mkdir(parents=True, exist_ok=True)

result = db_table_create(database_file_path=str(database_path))
print(result)

if result["status"] == "ERROR":
    raise RuntimeError(result["message"])
```

The initializer uses `CREATE TABLE IF NOT EXISTS`. It creates missing tables but **does not migrate, validate, or replace existing table definitions**.

## Configuration

`main.py` calls `load_dotenv()` and then reads the following environment variables:

| Variable | Default | Parsing | Current effect |
| --- | --- | --- | --- |
| `USER_COUNT` | `10` | `int(...)` | Loaded; user-generation invocation is commented out |
| `POST_COUNT` | `100` | `int(...)` | Loaded; post-generation invocation is commented out |

Existing process environment variables take precedence over `.env` values under the default `load_dotenv()` behavior. No positive-range validation is implemented for these counts.

Other settings are currently defined in code:

| Setting | Current value or behavior |
| --- | --- |
| Main database location | `Path.cwd() / "database" / "DummySocialMedia.db"` |
| Database reset policy | Delete the existing file on every entry-point run |
| Legacy timestamp time zone | `Asia/Kolkata` |
| Legacy identifier format | Eight characters from uppercase ASCII letters and digits |
| User/post query sample size | At most 100 records, selected with `ORDER BY RANDOM()` |
| Randomness | `secrets` for identifiers, mappings, and reactions; Faker for synthetic content |

There is no environment variable for the database path, random seed, query limit, or time zone. Functions accept a database path directly, but the entry point derives its path from the **current working directory**, not the location of `main.py`.

## Database schema

The schema in `dummydatageneration/dbtablecreate.py` separates account credentials from profile information and stores authorship directly on posts.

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

Every application table includes:

| Column | Type | Definition |
| --- | --- | --- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT`; internal row identifier |
| `row_created_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP`; insertion timestamp |

SQLite's `CURRENT_TIMESTAMP` produces UTC text in `YYYY-MM-DD HH:MM:SS` format. This differs from the time-zone-aware ISO 8601 strings written by the legacy generators.

### `users` — accounts and credentials

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly eight characters |
| `user_email` | `TEXT` | Required, unique, must match `LIKE '%@%'` |
| `user_password_hash` | `TEXT` | Required, at most 100 characters |
| `user_is_verified` | `INTEGER` | Default `0`; allowed non-null values: `0`, `1` |
| `user_account_status` | `TEXT` | Default `'active'`; allowed non-null values: `'active'`, `'suspended'`, `'deleted'` |

The email check only verifies the presence of `@`; it is not comprehensive email validation. Verification and account-status fields have defaults and checks, but are not declared `NOT NULL`.

### `profiles` — public-facing profile information

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly eight characters; references `users.user_id` |
| `user_first_name` | `TEXT` | Required |
| `user_last_name` | `TEXT` | Optional |
| `user_name` | `TEXT` | Stored generated column; computed from first and last name |
| `user_birth_day` | `INTEGER` | Required; default `1`; range `1`–`31` |
| `user_birth_month` | `INTEGER` | Required; default `1`; range `1`–`12` |
| `user_birth_year` | `INTEGER` | Required; default `1900`; minimum `1900` |
| `user_address` | `TEXT` | Required; default `'Unknown'` |
| `user_city` | `TEXT` | Required; default `'Unknown'` |
| `user_country` | `TEXT` | Required; default `'Unknown'` |
| `user_bio` | `TEXT` | Required; default `'Unknown'` |

The generated username expression is:

```sql
lower(user_first_name || coalesce(user_last_name, ''))
```

There is no inserted separator between the two names, and no uniqueness constraint on the resulting `user_name`. Generated columns cannot be supplied directly in an `INSERT` statement. Birth-date checks validate individual components, not complete calendar dates, and there is no stored `user_age` column.

### `follows` — directed follow relationships

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `follower_user_id` | `TEXT` | Required, exactly eight characters; references `users.user_id` |
| `following_user_id` | `TEXT` | Required, exactly eight characters; references `users.user_id` |

`UNIQUE (follower_user_id, following_user_id)` prevents duplicate directed follow pairs. The schema does not prohibit a user from following themselves.

### `posts` — content and authorship

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, unique, exactly eight characters |
| `user_id` | `TEXT` | Required, exactly eight characters; references `profiles.user_id` |
| `post_title` | `TEXT` | Required |
| `post_body` | `TEXT` | Required |
| `post_visibility` | `TEXT` | Default `'public'`; allowed non-null values: `'public'`, `'followers'`, `'private'` |

The table also declares `UNIQUE (post_id, user_id)`. Authorship is represented by `posts.user_id`; the current schema has no separate `post_to_user_map` table. Visibility is stored metadata, not an implemented access-control policy.

### `likes` — positive and negative reactions

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly eight characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly eight characters; references `profiles.user_id` |
| `like_status` | `TEXT` | Required; exactly `'Like'` or `'Dislike'` |

`UNIQUE (post_id, user_id)` allows at most one reaction row per user–post pair. The current schema's spelling **`Dislike`** differs from the legacy generator and helpers' **`DisLiKe`**.

### `comments` — post discussion

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly eight characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly eight characters; references `profiles.user_id` |
| `comment_content` | `TEXT` | Required |

There is no unique user–post constraint on comments, so a user may have multiple comments on a post.

## Data-generation modules

> [!NOTE]
> The following describes the generators **as implemented**, not a currently working pipeline against `db_table_create()`. Merely uncommenting their calls in `main.py` does not resolve the schema differences.

### User profiles: `dummy_users_generator()`

For each requested user, the function:

1. Generates an eight-character ID using `secrets.choice()` and checks for an existing ID in `profiles`.
2. Uses `Faker()` with its default locale to generate a name, email, street address, city, and country.
3. Generates an age between **18 and 60**, inclusive.
4. Hashes the generated **user ID itself** with Argon2.
5. Inserts the profile with an `Asia/Kolkata` ISO 8601 timestamp and commits after the insertion loop.

The password hasher uses these parameters:

| Parameter | Value |
| --- | --- |
| `time_cost` | `3` |
| `memory_cost` | `65536` KiB, approximately 64 MiB |
| `parallelism` | `4` |
| `hash_len` | `32` bytes |
| `salt_len` | `16` bytes |

The default `PasswordHasher` algorithm is Argon2id. The resulting encoded hash is stored, not a plaintext password; however, its input is the publicly stored user ID, so this is **not a secure real-account credential design**.

**Compatibility boundary:** the legacy insertion expects writable `user_name`, `user_age`, `user_email`, `user_password_hash`, and `row_inserted_at` fields in `profiles`. The current schema instead generates `user_name`, uses birth-date fields, stores credentials in `users`, and names timestamps `row_created_at`. The function does not insert account records into `users`.

### Posts: `random_post_generator()`

- Generates unique eight-character post IDs, checking for collisions in `post_details`.
- Builds each title from **10–20 Faker words**, then capitalizes it.
- Builds each body from **3–5 paragraphs**, each containing **50–100 Faker words**.
- Appends a period to each paragraph and separates paragraphs with two newline characters.
- Stores a time-zone-aware `Asia/Kolkata` ISO 8601 timestamp as `post_inserted_at`.
- Commits after the post insertion loop.

The text is random word-based content, not guaranteed to be semantically coherent. This function writes to legacy `post_details`, which the current initializer does not create.

### Authors: `post_to_user_mapping()`

The function loads all profile IDs and all legacy post IDs, selects one user for each post using `secrets.choice()`, and inserts the relationships into `post_to_user_map` with `row_inserted_at` timestamps.

Posts may share an author, and some users may receive no posts. If posts exist but there are no profiles, random author selection fails. The current schema represents this relationship directly in `posts.user_id`, rather than in a mapping table.

### Reactions: `post_like_map()`

The function creates an **exhaustive user–post reaction matrix**, not a sparse engagement sample:

```text
reaction_count = number_of_posts × number_of_users
```

It randomly selects pairs, tracks already selected pairs in an in-memory set, and continues until every possible pair has been inserted into legacy `post_like_map`. Each pair independently receives either `'Like'` or `'DisLiKe'`.

For a compatible legacy database with 10 users and 100 posts:

| Generated entity | Expected count after one complete generation pass |
| --- | --- |
| Profiles | `10` |
| Posts | `100` |
| Author mappings | `100` |
| Reaction rows | `1,000` |

Every user reacts to every post, including potentially their own posts. A pair is unique within the function's current run; the function does not load existing reaction pairs before starting. Repeated invocations are therefore not guaranteed to be idempotent.

## Query helpers

The files in `apibackend/` define **Python functions**, despite their endpoint-oriented names. They do not provide HTTP URLs, request handlers, authentication, or a listening server.

All three helpers use a caller-supplied database path and return a response dictionary. On successful data retrieval, `message` contains a **JSON string**, not an already decoded list.

### `users_api_endpoint()`

Queries legacy `profiles` using `ORDER BY RANDOM() LIMIT 100` and serializes these fields:

```json
[
  {
    "user_name": "Jordan Example",
    "user_age": 32,
    "user_email": "jordan@example.com",
    "user_address": "123 Example Street",
    "user_city": "Example City",
    "user_country": "Example Country"
  }
]
```

This is an illustrative **decoded legacy payload**. On the current schema, the query fails because `profiles.user_age` and `profiles.user_email` do not exist. The helper does not return user IDs, password hashes, or timestamps.

### `posts_api_endpoint()`

Selects up to 100 random records from legacy `post_details`, then fetches author names and reactions for the selected post IDs using parameterized queries against the legacy mapping tables.

An illustrative decoded payload is:

```json
[
  {
    "author_name": "Jordan Example",
    "post_title": "Example generated post title",
    "post_body": "First example paragraph.\n\nSecond example paragraph.",
    "like_count": 2,
    "dislike_count": 1,
    "liked_users_list": ["Alex Example", "Taylor Example"],
    "disliked_users_list": ["Morgan Example"]
  }
]
```

Missing author mappings produce `"Unknown"`; missing reaction mappings produce empty lists and zero counts. The payload does not include `post_id`, `user_id`, or timestamps. Reaction classification recognizes only the legacy spellings `'Like'` and `'DisLiKe'`.

There are no pagination parameters, visibility checks, or configurable limits. Random sampling does not provide stable page ordering.

### `reactions_api_endpoint()`

Accepts a post ID and a case-sensitive `reaction_status`:

| Accepted argument | Meaning |
| --- | --- |
| `"Like"` | Return names of users with positive legacy reactions |
| `"DisLiKe"` | Return names of users with negative legacy reactions |

The helper joins legacy `post_like_map` with `profiles` and returns a JSON-encoded list of names, for example:

```json
["Alex Example", "Taylor Example"]
```

No result limit or explicit ordering is applied. `"Dislike"`, despite being valid in the current `likes` schema, is rejected by this helper. The caller must obtain a post ID separately because the post helper does not include it in its response.

### Calling a helper and decoding a response

This example handles both query errors and the helpers' special missing-database response:

```python
import json

from apibackend.usersapiendpoint import users_api_endpoint

result = users_api_endpoint("database/DummySocialMedia.db")

if result["status"] == "ERROR":
    print(f'[{result["file_name"]}:S{result["step"]}] {result["message"]}')
elif result["step"] == "2":
    # Missing databases are reported as SUCCESS with a plain-text message.
    print(result["message"])
else:
    users = json.loads(result["message"])
    print(users)
```

Against a database produced by the current initializer, this example reports the documented schema error. Successful data decoding requires a compatible legacy database; the repository does not currently provide a legacy-schema initializer or migration adapter.

## Response contract and error handling

Generator and query functions return the same four string-valued fields:

| Field | Meaning |
| --- | --- |
| `status` | `"SUCCESS"` or `"ERROR"` |
| `file_name` | Logical component identifier, such as `"DB-Table-Create"` |
| `step` | Numbered processing stage, represented as a string |
| `message` | Success description, exception message, or JSON-encoded query result |

Example schema-creation response:

```json
{
  "status": "SUCCESS",
  "file_name": "DB-Table-Create",
  "step": "9",
  "message": "Table Created Successfully"
}
```

Example legacy query failure against the current database:

```json
{
  "status": "ERROR",
  "file_name": "Posts-API-Endpoint",
  "step": "3",
  "message": "no such table: post_details"
}
```

Important behavior:

- Functions catch exceptions at numbered stages and usually return error dictionaries rather than propagating those exceptions.
- A missing database is returned by the query helpers as `status="SUCCESS"`, `step="2"`, and `message="Database File Does Not Exist"`. This message is plain text, not JSON.
- The active schema call in `main.py` exits with code `1` if it receives an `ERROR` response from `db_table_create()`.
- Other entry-point exception handlers print an error and may continue execution. A zero process exit code alone is not sufficient proof that every intended stage completed.
- Schema creation uses separate connections and commits for each table, so it is not one atomic transaction. A later failure can leave a partially initialized database.

## Inspecting and validating the database

### Read-only Python inspection

After initialization, use this command to verify table counts and SQLite integrity without changing the database or accidentally creating a missing file:

```bash
uv run python - <<'PY'
from pathlib import Path
import sqlite3

database_path = Path("database/DummySocialMedia.db").resolve()
database_uri = f"{database_path.as_uri()}?mode=ro"
tables = ("users", "profiles", "follows", "posts", "likes", "comments")

with sqlite3.connect(database_uri, uri=True) as connection:
    for table in tables:
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} row(s)")
    print("Integrity:", connection.execute("PRAGMA integrity_check").fetchone()[0])
    print("Foreign-key violations:", connection.execute("PRAGMA foreign_key_check").fetchall())
PY
```

A fresh entry-point run should report zero rows in every table, `Integrity: ok`, and an empty foreign-key violation list.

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

`table_xinfo` includes the generated `user_name` column, unlike `table_info`. The foreign-key check inspects stored relationships; it does not enable enforcement on application connections.

### Queries for the current schema

These queries target the current schema rather than the legacy helpers. They return no records immediately after initialization because the tables are empty.

**Account and profile information:**

```sql
SELECT
    u.user_id,
    u.user_email,
    p.user_name,
    p.user_city,
    p.user_country,
    u.user_account_status
FROM users AS u
JOIN profiles AS p ON p.user_id = u.user_id
ORDER BY u.id;
```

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

The second query demonstrates the current table and reaction names; it is not an authorization-aware feed implementation.

## Troubleshooting

| Symptom | Explanation and next step |
| --- | --- |
| Database is empty after `uv run main.py` | Expected: only schema creation is enabled. Counts in `.env` do not activate commented-out generator calls. |
| Previous database records disappear | The entry point intentionally unlinks the database before initialization. Restore a backup if available; preserve a copy before future runs. |
| `cannot INSERT into generated column "user_name"` | The legacy user generator attempts to write the current generated column. The generator must be aligned with the account/profile schema before use. |
| `no such table: post_details`, `post_to_user_map`, or `post_like_map` | A legacy module is running against the current schema. Those tables are not created by `db_table_create()`. |
| `no such column: user_age` | The legacy user query expects an age field in `profiles`; the current schema stores birth-date components instead. |
| Reaction argument `Dislike` is rejected | The legacy helper accepts exactly `Like` and `DisLiKe`; the current table accepts `Like` and `Dislike`. |
| `Database File Does Not Exist` with a success status | This is the query helpers' missing-file convention. Verify the supplied path and initialize the intended database first. |
| `unable to open database file` | Check directory permissions and paths. Direct initializer calls require the parent directory to exist; read-only inspection requires an existing database. |
| Configuration parsing reports an invalid integer | `USER_COUNT` and `POST_COUNT` are parsed with `int()`. Use integer values; the entry point does not provide comprehensive configuration validation. |
| `ModuleNotFoundError` for Faker, dotenv, or Argon2 | Run `uv sync --locked`, then execute through `uv run` from the repository root. |
| Python version cannot satisfy the project | Install the selected interpreter with `uv python install 3.15`; the project declares Python `>=3.15`. |
| Generated-column schema creation fails on an old SQLite build | Inspect `sqlite3.sqlite_version` and use SQLite 3.31.0 or newer. |
| `ZoneInfoNotFoundError` for `Asia/Kolkata` | Install IANA time-zone data for the system or supply the Python `tzdata` package; it is not currently a declared project dependency. |

## Security, performance, and operational considerations

### Security and data handling

- **Development data only:** fictional records and demo password hashes are not a production account system. The legacy password input is the user ID, not an independently chosen secret.
- **No authentication or authorization:** there is no login flow, permission layer, visibility enforcement, or HTTP service.
- **Local storage:** SQLite files and backups are not encrypted by this application. Git ignore rules prevent routine tracking, not local access or accidental disclosure.
- **Declared versus enforced relationships:** enable `PRAGMA foreign_keys = ON` on every relevant connection in any future integration that needs referential integrity. Setting it once in a separate SQLite shell does not change the application's connections.
- **Parameterized record values:** generator inserts and helper queries use bound parameters for values. SQL result serialization is not HTML sanitization; downstream interfaces must still handle content appropriately.

### Performance and reproducibility

- **Dense reactions scale multiplicatively:** for `U` users and `P` posts, the legacy reaction generator inserts `U × P` rows. For example, 1,000 users and 10,000 posts imply 10 million reaction records.
- **Random pair rejection adds overhead:** collecting every pair by repeated random selection takes approximately `N log N` draws in expectation for `N = U × P`, with an in-memory set proportional to `N`. The final unselected pairs become progressively harder to sample.
- **Argon2 is intentionally resource-intensive:** each legacy user hash uses roughly 64 MiB of configured Argon2 working memory, along with the configured time cost and parallelism.
- **Random query ordering can become expensive:** `ORDER BY RANDOM() LIMIT 100` is convenient for samples but is not a scalable pagination strategy for large tables.
- **No reproducible seed interface:** `secrets`-based identifiers and selections, Faker content, and randomly salted hashes vary between runs. Seeding Faker alone would not make the full dataset deterministic.
- **No coordinated pipeline transaction:** each function manages its own database work. Error paths do not consistently guarantee connection cleanup, and the code does not provide a pipeline-wide rollback, migration system, or retry policy.
- **Reruns are not incremental orchestration:** `main.py` resets the database, while direct legacy generator calls may append data, repeat mappings, or fail on constraints. Neither mode implements a resumable seeding workflow.

## Development notes

The repository currently contains no automated test suite, configured CI workflow, or HTTP-server dependency. Schema and behavior checks can be performed with temporary databases and the inspection commands above.

Before enabling a complete generation workflow, the integration needs to address these known boundaries:

1. Insert account credentials into `users` and profile attributes into the current `profiles` layout without writing generated columns.
2. Generate records in `posts` and store authorship in `posts.user_id`.
3. Target `likes` and use the current `Like`/`Dislike` values consistently.
4. Update query helpers for the current joins and payload requirements.
5. Decide on foreign-key enforcement, count validation, reset safeguards, and transaction handling.
6. Add follow/comment generators or an HTTP layer only if those features are required.

These are development considerations, **not features implemented by this documentation**.

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the complete terms.

The MIT License permits use, copying, modification, merging, publication, distribution, sublicensing, and sale of the software, provided that the copyright and permission notices are retained in copies or substantial portions of the software.

The software is provided **"AS IS"**, without warranty of any kind. Refer to the license file for the full warranty disclaimer and limitation of liability.

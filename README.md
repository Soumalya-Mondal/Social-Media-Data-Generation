# Social Media Data Generation

**A Python and SQLite foundation for synthetic social-media datasets, relational modeling, and JSON query helpers.**

The project combines a relational social-media schema with generators for fictional accounts, profiles, and follow relationships. It also includes legacy modules for posts, author assignments, reactions, and JSON queries. It is intended as a development and experimentation tool for working with social-media-shaped data without relying on a live platform or real user records.

**Project version:** `0.1.0` · **Python requirement:** `>=3.15` · **Storage:** SQLite · **Dependency management:** uv · **License:** [MIT](LICENSE)

> [!IMPORTANT]
> **Current implementation status:** running `main.py` creates six tables, populates `users` and `profiles`, and generates random `follows`. Post generation, author mapping, and reaction generation remain commented out and target an older schema, as do the query helpers. The default run produces an account/profile/follow dataset, not a complete social-media dataset or a REST API.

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
2. **Synthetic data generation:** populate accounts, profiles, and follows; retain legacy generators for post content, authorship, and reactions.
3. **Data retrieval:** read selected database records and return JSON-encoded results through ordinary Python functions.

Their integration status differs in the current source:

| Component | Current behavior | Availability |
| --- | --- | --- |
| Database initialization | Creates `users`, `profiles`, `follows`, `posts`, `likes`, and `comments` | Active in `main.py` |
| Account and profile generation | Inserts account credentials into `users` and identity, birth-date, address, and bio data into `profiles` | Active in `main.py`; compatible with the current schema |
| Follow generation | Samples directed user pairs, excluding self-follows and duplicates within the run | Active in `main.py`; compatible with the current schema |
| Post generation | Generates titles and multi-paragraph bodies | Requires legacy `post_details`; invocation disabled |
| Author mapping | Assigns each post to a randomly selected profile | Requires legacy `post_details` and `post_to_user_map`; invocation disabled |
| Reaction generation | Generates one reaction for every user–post pair | Requires legacy `post_details` and `post_like_map`; invocation disabled |
| Query helpers | Return user, post, and reaction data as JSON strings | Importable functions; incompatible with the newly initialized schema |
| Comment generation | The `comments` table exists in the current schema | No generator implemented |
| HTTP service | No web framework, routes, or server entry point | Not implemented |

With non-negative configured counts, after a successful run, `users` and `profiles` contain the requested user count, `follows` contains the successfully sampled unique pairs, and `posts`, `likes`, and `comments` are empty.

## Architecture and repository structure

### Active generation flow

```mermaid
flowchart TD
    A[Run main.py from the repository root] --> B[Load .env and parse user/post counts]
    B --> C[Create the database directory]
    C --> D[Delete DummySocialMedia.db if it exists]
    D --> E[Call db_table_create]
    E --> F[Create six tables in SQLite]
    F --> G[Generate accounts in users]
    G --> H[Generate profiles for all account IDs]
    H --> I[Read FOLLOWERS_COUNT and generate follows]
    I --> J[Leave posts, likes, and comments empty]
```

The entry point prints a result for schema creation, user/profile generation, and follow generation. The three remaining generator invocations—posts, author mappings, and reactions—are commented out. The query helpers are not called by the entry point.

### Repository layout

```text
Social-Media-Data-Generation/
├── main.py                         # Reset database; create schema, users/profiles, and follows
├── dummydatageneration/
│   ├── dbtablecreate.py             # Current six-table SQLite schema
│   ├── dummyusersgenerator.py       # Current account and profile generator
│   ├── dummyfollowersgeneration.py  # Current directed-follow generator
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
| `dummydatageneration.dummyusersgenerator` | `dummy_users_generator(database_file_path: str, user_count: int)` | Insert accounts, then profiles for all account IDs |
| `dummydatageneration.dummyfollowersgeneration` | `dummy_followers_generation(database_file_path: str, followers_count: int)` | Attempt random, non-self follow relationships |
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
- IANA time-zone data for `Asia/Kolkata` when running the active user/profile and follow generators, or the legacy post/author generators. Some systems need an additional system time-zone package or the Python `tzdata` package.

SQLite is accessed through Python's standard-library `sqlite3` module; no separate database server is required. The SQLite command-line tool is optional.

### Direct dependencies

| Dependency | Declared requirement | Version in `uv.lock` | Role |
| --- | --- | --- | --- |
| `argon2-cffi` | `>=25.1.0` | `25.1.0` | Password hashing in the account generator |
| `faker` | `>=40.69.0` | `40.69.0` | Fictional names, emails, birth dates, addresses, bios, and legacy post text |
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
USER_COUNT=100
FOLLOWERS_COUNT=100
POST_COUNT=10
```

These are the values in `.env.example`, not the fallback defaults in `main.py`. `USER_COUNT` controls account/profile generation; `FOLLOWERS_COUNT` controls follow-generation **attempts**, not a guaranteed number of rows. `POST_COUNT` is parsed but has no effect while post generation remains disabled.

### 3. Preserve an existing database if needed

If `database/DummySocialMedia.db` already exists and contains data you want to keep, copy it before running the entry point. For example, with database connections closed and a backup filename that does not already exist:

```bash
cp database/DummySocialMedia.db database/DummySocialMedia.backup.db
```

Do not run this copy command when there is no existing database. Backups inside `database/` are also ignored by Git.

### 4. Generate the supported dataset

> **Destructive operation:** this command replaces `database/DummySocialMedia.db` if it exists.

```bash
uv run main.py
```

With the example configuration and no existing database, a successful run prints:

```text
SUCCESS - Table Created Successfully
SUCCESS - 100 User(s) Generated And Inserted Successfully
SUCCESS - <actual-follow-count> Follower(s) Generated And Inserted Successfully
```

`<actual-follow-count>` is a placeholder for the number of inserted follow pairs. Duplicate samples are skipped, so this may be less than `FOLLOWERS_COUNT`. Existing environment variables or a different `.env` can also change the counts.

If a database already existed, its removal is reported before those messages:

```text
SUCCESS - Existing Database File Removed: <repository-root>/database/DummySocialMedia.db
```

The resulting database contains six application tables. With the example configuration, a successful fresh run inserts 100 accounts and 100 profiles, up to 100 follows, and no posts, likes, or comments. See [Inspecting and validating the database](#inspecting-and-validating-the-database) for read-only checks.

### Alternative: initialize a separate database programmatically

Unlike `main.py`, `db_table_create()` does **not** delete an existing database or generate any records. The caller must create the parent directory first.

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
| `USER_COUNT` | `10` | `int(...)` | Number of new account records; profiles are then generated for all account IDs |
| `FOLLOWERS_COUNT` | `100` | `int(...)` | Number of random follow-generation attempts; read immediately before calling the follow generator |
| `POST_COUNT` | `100` | `int(...)` | Loaded; post-generation invocation is commented out |

Existing process environment variables take precedence over `.env` values under the default `load_dotenv()` behavior. `.env.example` overrides the fallbacks with 100 users, 100 follow attempts, and 10 posts. No positive-range validation is implemented for these counts. Use at least two users for meaningful follow generation; zero users with positive follow attempts produces an error, while one user produces no follows.

Other settings are currently defined in code:

| Setting | Current value or behavior |
| --- | --- |
| Main database location | `Path.cwd() / "database" / "DummySocialMedia.db"` |
| Database reset policy | Delete the existing file on every entry-point run |
| Generated timestamp time zone | `Asia/Kolkata`; ISO 8601 text with a `+05:30` offset |
| Generated user/post identifier format | 12 characters from uppercase ASCII letters and digits |
| Generated profile birth-year range | `1900`–`2024`, inclusive; the upper bound is hard-coded |
| User/post query sample size | At most 100 records, selected with `ORDER BY RANDOM()` |
| Randomness | `secrets` for identifiers, verification/account status, follow pairs, author mappings, and reactions; Faker for synthetic content |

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
| `row_created_at` | `TEXT` | `NOT NULL` with no default; callers must supply an insertion timestamp |

The active account/profile and follow generators supply time-zone-aware ISO 8601 timestamps in `Asia/Kolkata`. The schema itself does not generate timestamps or validate their format. Manual inserts into any of the six tables must include `row_created_at`.

### `users` — accounts and credentials

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 12 characters |
| `user_email` | `TEXT` | Required; must match `LIKE '%@%'`; not unique |
| `user_password_hash` | `TEXT` | Required, at most 100 characters |
| `user_is_verified` | `INTEGER` | Default `0`; allowed non-null values: `0`, `1` |
| `user_account_status` | `TEXT` | Default `'active'`; allowed non-null values: `'active'`, `'suspended'`, `'deleted'` |

The email check only verifies the presence of `@`; it is not comprehensive email validation, and duplicate emails are allowed. Verification and account-status fields have defaults and checks, but are not declared `NOT NULL`.

### `profiles` — public-facing profile information

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `user_id` | `TEXT` | Required, unique, exactly 12 characters; references `users.user_id` |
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
| `follower_user_id` | `TEXT` | Required, exactly 12 characters; references `users.user_id` |
| `following_user_id` | `TEXT` | Required, exactly 12 characters; references `users.user_id` |

`UNIQUE (follower_user_id, following_user_id)` prevents duplicate directed follow pairs. The schema does not prohibit a user from following themselves, but the active follow generator excludes self-follows.

### `posts` — content and authorship

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, unique, exactly 12 characters |
| `user_id` | `TEXT` | Required, exactly 12 characters; references `profiles.user_id` |
| `post_title` | `TEXT` | Required |
| `post_body` | `TEXT` | Required |
| `post_visibility` | `TEXT` | Default `'public'`; allowed non-null values: `'public'`, `'followers'`, `'private'` |

The table also declares `UNIQUE (post_id, user_id)`. Authorship is represented by `posts.user_id`; the current schema has no separate `post_to_user_map` table. Visibility is stored metadata, not an implemented access-control policy.

### `likes` — positive and negative reactions

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly 12 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly 12 characters; references `profiles.user_id` |
| `like_status` | `TEXT` | Required; exactly `'Like'` or `'Dislike'` |

`UNIQUE (post_id, user_id)` allows at most one reaction row per user–post pair. The current schema's spelling **`Dislike`** differs from the legacy generator and helpers' **`DisLiKe`**.

### `comments` — post discussion

| Column | Type | Constraints and purpose |
| --- | --- | --- |
| `post_id` | `TEXT` | Required, exactly 12 characters; references `posts.post_id` |
| `user_id` | `TEXT` | Required, exactly 12 characters; references `profiles.user_id` |
| `comment_content` | `TEXT` | Required |

There is no unique user–post constraint on comments, so a user may have multiple comments on a post.

## Data-generation modules

> [!NOTE]
> Account/profile and follow generation work with `db_table_create()` and are enabled in `main.py`. The post, author-mapping, and reaction generators below are legacy modules; merely uncommenting their calls does not resolve their schema differences.

### Accounts and profiles: `dummy_users_generator()`

The function runs in two phases.

**Accounts:** for each requested user, it generates a unique 12-character ID, checking for collisions in `users`; generates an email using `Faker()` with its default locale; hashes the **user ID itself** with Argon2; randomly selects verification status `0` or `1` and account status `'active'` or `'suspended'`; and supplies a `row_created_at` timestamp. The account insertion loop is then committed. The schema also permits `'deleted'`, but the generator does not select it.

**Profiles:** it fetches **all** IDs from `users`, then generates a first/last name, birth date, street address, city, country, and bio for each. Birth years range from **1900 to 2024**, inclusive, with month lengths and leap years taken into account; there is no adult-age restriction or stored age. Bios use `Faker.text(max_nb_chars=200)` with newlines replaced by spaces. Each profile gets its own timestamp, and SQLite computes `user_name` from the two names. The profile insertion loop is committed separately.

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

### Follow relationships: `dummy_followers_generation()`

The function loads all IDs from `users` and makes `followers_count` random-pair attempts. For each attempt, it:

1. Selects a follower using `secrets.choice()`.
2. Selects a different account to follow, excluding the follower from the candidate list.
3. Skips a pair already selected during the current call, without retrying that attempt.
4. Inserts the new pair into `follows` with a `row_created_at` timestamp.

The loop is committed once, and the success message reports the **actual inserted pair count**. `FOLLOWERS_COUNT` does not mean followers per user or a guaranteed total: for `U` users and `F` non-negative attempts, at most `min(F, U × (U - 1))` pairs can be inserted. Both directions of a pair may exist, and some accounts may receive no followers.

With zero users, positive attempts fail during random selection. With one user, every attempt is skipped because there is no other account to follow. Existing database pairs are not loaded into the in-memory set, so repeated direct calls can fail on the unique-pair constraint. Negative counts are not rejected; their loops make no attempts.

### Posts: `random_post_generator()`

- Generates unique 12-character post IDs, checking for collisions in `post_details`.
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

For a compatible legacy database containing 10 profiles and 100 generated posts, one complete author/reaction generation pass produces:

| Generated entity | Expected count after one complete generation pass |
| --- | --- |
| Profiles already present | `10` |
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
- The active schema, user/profile, and follow calls in `main.py` exit with code `1` if a function returns an `ERROR` response.
- Other entry-point exception handlers print an error and may continue execution. A zero process exit code alone is not sufficient proof that every intended stage completed.
- Schema creation uses separate connections and commits for each table, so it is not one atomic transaction. A later failure can leave a partially initialized database.

## Inspecting and validating the database

### Read-only Python inspection

After running `main.py`, use this command to verify table counts and SQLite integrity without changing the database or accidentally creating a missing file:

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

With non-negative configured counts, a successful fresh entry-point run should report `USER_COUNT` rows in both `users` and `profiles`, a variable follow count no greater than `FOLLOWERS_COUNT`, zero rows in `posts`, `likes`, and `comments`, `Integrity: ok`, and an empty foreign-key violation list. Negative counts are accepted but their generation loops make no attempts, so the corresponding tables remain empty on a fresh run. A database created only by `db_table_create()` has zero rows in all six tables.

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

These queries target the current schema rather than the legacy helpers. The account/profile query returns generated users after a successful `main.py` run. The post query returns no records until compatible post records are inserted separately.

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

The post query demonstrates the current table and reaction names; it is not an authorization-aware feed implementation.

## Troubleshooting

| Symptom | Explanation and next step |
| --- | --- |
| `posts`, `likes`, and `comments` are empty after `uv run main.py` | Expected: post/author/reaction calls remain disabled, and there is no comment generator. `users`, `profiles`, and `follows` are the active generation targets. |
| `users` or `profiles` are empty after a run | Check the console for errors and verify `USER_COUNT`. Zero or negative user counts create no new accounts. A schema-only `db_table_create()` call never inserts data. |
| Fewer follows than `FOLLOWERS_COUNT` | The count is an attempt budget. Duplicate pairs are skipped without retries; self-follows are excluded. |
| Follow generation reports `Cannot choose from an empty sequence` | There are no accounts to sample. Generate users first, or set `FOLLOWERS_COUNT=0` for a schema-only run with no users. |
| Direct generator reruns fail with a unique-constraint error | User generation retries profiles for all existing accounts; follow generation does not check existing database pairs. These functions are not idempotent. Use a separate fresh database for experiments rather than rerunning against data you need to keep. |
| Previous database records disappear | The entry point intentionally unlinks the database before initialization. Restore a backup if available; preserve a copy before future runs. |
| `cannot INSERT into generated column "user_name"` | Manual or older code is supplying a generated column. Omit `user_name`; the current user generator already does this. |
| `NOT NULL constraint failed: ...row_created_at` | All current tables require an explicit timestamp; there is no timestamp default. |
| Identifier length check fails | Current user/post IDs and relationship IDs must be exactly 12 characters, not eight. |
| `no such table: post_details`, `post_to_user_map`, or `post_like_map` | A legacy module is running against the current schema. Those tables are not created by `db_table_create()`. |
| `no such column: user_age` | The legacy user query expects an age field in `profiles`; the current schema stores birth-date components instead. |
| Reaction argument `Dislike` is rejected | The legacy helper accepts exactly `Like` and `DisLiKe`; the current table accepts `Like` and `Dislike`. |
| `Database File Does Not Exist` with a success status | This is the query helpers' missing-file convention. Verify the supplied path and initialize the intended database first. |
| `unable to open database file` | Check directory permissions and paths. Direct initializer calls require the parent directory to exist; read-only inspection requires an existing database. |
| Configuration parsing reports an invalid integer | `USER_COUNT`, `FOLLOWERS_COUNT`, and `POST_COUNT` are parsed with `int()`. Follow-count parsing happens after database reset and account/profile generation; invalid input can leave those records without follows and still exit zero. Use integer values and inspect console errors. |
| `ModuleNotFoundError` for Faker, dotenv, or Argon2 | Run `uv sync --locked`, then execute through `uv run` from the repository root. |
| Python version cannot satisfy the project | Install the selected interpreter with `uv python install 3.15`; the project declares Python `>=3.15`. |
| Generated-column schema creation fails on an old SQLite build | Inspect `sqlite3.sqlite_version` and use SQLite 3.31.0 or newer. |
| `ZoneInfoNotFoundError` for `Asia/Kolkata` | Install IANA time-zone data for the system or supply the Python `tzdata` package; it is not currently a declared project dependency. |

## Security, performance, and operational considerations

### Security and data handling

- **Development data only:** fictional records and demo password hashes are not a production account system. The account generator's password input is the user ID, not an independently chosen secret.
- **No authentication or authorization:** there is no login flow, permission layer, visibility enforcement, or HTTP service.
- **Local storage:** SQLite files and backups are not encrypted by this application. Git ignore rules prevent routine tracking, not local access or accidental disclosure.
- **Declared versus enforced relationships:** enable `PRAGMA foreign_keys = ON` on every relevant connection in any future integration that needs referential integrity. Setting it once in a separate SQLite shell does not change the application's connections.
- **Parameterized record values:** generator inserts and helper queries use bound parameters for values. SQL result serialization is not HTML sanitization; downstream interfaces must still handle content appropriately.

### Performance and reproducibility

- **Dense reactions scale multiplicatively:** for `U` users and `P` posts, the legacy reaction generator inserts `U × P` rows. For example, 1,000 users and 10,000 posts imply 10 million reaction records.
- **Random pair rejection adds overhead:** collecting every pair by repeated random selection takes approximately `N log N` draws in expectation for `N = U × P`, with an in-memory set proportional to `N`. The final unselected pairs become progressively harder to sample.
- **Argon2 is intentionally resource-intensive:** each generated account hash uses roughly 64 MiB of configured Argon2 working memory, along with the configured time cost and parallelism.
- **Follow attempts are not an exact target:** duplicates consume the attempt budget, and rebuilding the non-self candidate list on each attempt adds work proportional to the user count. Large budgets do not guarantee a complete follow graph.
- **Random query ordering can become expensive:** `ORDER BY RANDOM() LIMIT 100` is convenient for samples but is not a scalable pagination strategy for large tables.
- **No reproducible seed interface:** `secrets`-based identifiers and selections, Faker content, and randomly salted hashes vary between runs. Seeding Faker alone would not make the full dataset deterministic.
- **No coordinated pipeline transaction:** each function manages its own database work, and accounts are committed before profiles. Error paths do not consistently guarantee connection cleanup, and the code does not provide a pipeline-wide rollback, migration system, or retry policy.
- **Reruns are not incremental orchestration:** `main.py` resets the database. Direct account/profile and follow generator calls may leave partial results or fail on existing records; legacy generators may append data or repeat mappings. Neither mode implements a resumable seeding workflow.

## Development notes

The repository currently contains no automated test suite, configured CI workflow, or HTTP-server dependency. Schema and behavior checks can be performed with temporary databases and the inspection commands above.

Before enabling a complete generation workflow, the integration needs to address these known boundaries:

1. Generate records in `posts` and store authorship in `posts.user_id`, rather than using legacy post and mapping tables.
2. Target `likes`, use the current `Like`/`Dislike` values consistently, and supply required `row_created_at` values.
3. Update query helpers to join `users` and `profiles`, handle birth-date fields, and query the current post/reaction tables.
4. Decide on foreign-key enforcement, count validation, reset safeguards, transaction handling, and safe generator reruns.
5. Decide whether follow generation should remain attempt-based or guarantee a requested count within the available-pair limit.
6. Add a comment generator or an HTTP layer only if those features are required.

These are development considerations, **not features implemented by this documentation**.

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the complete terms.

The MIT License permits use, copying, modification, merging, publication, distribution, sublicensing, and sale of the software, provided that the copyright and permission notices are retained in copies or substantial portions of the software.

The software is provided **"AS IS"**, without warranty of any kind. Refer to the license file for the full warranty disclaimer and limitation of liability.

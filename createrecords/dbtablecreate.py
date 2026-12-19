# Define "db_table_create" Function
def db_table_create(dummy_database_file_path: str, log_database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object And Log File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
        log_database_file_path_object = Path(log_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '2', 'message' : str(error)}

    # Create "server_log" Table:S3
    try:
        server_log_table_create_db_connection = sqlite3.connect(log_database_file_path_object)
        server_log_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS server_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT NOT NULL CHECK (method IN ('GET', 'POST')),
                request_http_headers TEXT NOT NULL DEFAULT '{}',
                endpoint TEXT NOT NULL,
                parameter TEXT NOT NULL,
                status_code INTEGER NOT NULL CHECK (status_code IN (200, 400, 500)),
                response_http_headers TEXT NOT NULL DEFAULT '{}',
                response_size_in_bytes INTEGER NOT NULL DEFAULT 0,
                client_ip TEXT NOT NULL,
                row_inserted_at TEXT NOT NULL
            )
        ''')
        server_log_table_create_db_connection.commit()
        server_log_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '3', 'message' : str(error)}

    # Create "users" Table:S4
    try:
        users_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        users_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE CHECK (length(user_id) = 16),
                user_email TEXT NOT NULL DEFAULT 'default@default.com' CHECK (user_email LIKE '%@%'),
                user_password_hash TEXT NOT NULL CHECK (length(user_password_hash) <= 100),
                user_is_verified TEXT DEFAULT 'false' CHECK (user_is_verified IN ('true', 'false')),
                user_account_status TEXT DEFAULT 'active' CHECK (user_account_status IN ('active', 'suspended', 'deleted')),
                row_created_at TEXT NOT NULL
            )
        ''')
        users_table_create_db_connection.commit()
        users_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '4', 'message' : str(error)}

    # Create "profiles" Table:S5
    try:
        profiles_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        profiles_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE CHECK (length(user_id) = 16),
                user_first_name TEXT NOT NULL DEFAULT 'Unknown',
                user_last_name TEXT DEFAULT 'Unknown',
                user_name TEXT GENERATED ALWAYS AS (
                    lower(user_first_name || coalesce(user_last_name, ''))
                ) STORED,
                user_birth_day INTEGER NOT NULL DEFAULT 1 CHECK (user_birth_day BETWEEN 1 AND 31),
                user_birth_month INTEGER NOT NULL DEFAULT 1 CHECK (user_birth_month BETWEEN 1 AND 12),
                user_birth_year INTEGER NOT NULL DEFAULT 1900 CHECK (user_birth_year >= 1900),
                user_birth_date TEXT GENERATED ALWAYS AS (
                    printf('%02d-%s-%04d',
                        user_birth_day,
                        CASE user_birth_month
                            WHEN 1 THEN 'Jan'
                            WHEN 2 THEN 'Feb'
                            WHEN 3 THEN 'Mar'
                            WHEN 4 THEN 'Apr'
                            WHEN 5 THEN 'May'
                            WHEN 6 THEN 'Jun'
                            WHEN 7 THEN 'Jul'
                            WHEN 8 THEN 'Aug'
                            WHEN 9 THEN 'Sep'
                            WHEN 10 THEN 'Oct'
                            WHEN 11 THEN 'Nov'
                            WHEN 12 THEN 'Dec'
                        END,
                        user_birth_year
                    )
                ) STORED,
                user_address TEXT NOT NULL DEFAULT 'Unknown',
                user_country TEXT NOT NULL DEFAULT 'Unknown',
                user_country_code TEXT NOT NULL DEFAULT 'Unknown',
                user_city TEXT NOT NULL DEFAULT 'Unknown',
                user_city_code TEXT NOT NULL DEFAULT 'Unknown',
                user_bio TEXT NOT NULL DEFAULT 'Unknown',
                row_created_at TEXT NOT NULL,
                CONSTRAINT fk_profiles_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
        ''')
        profiles_table_create_db_connection.commit()
        profiles_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '5', 'message' : str(error)}

    # Create "follows" Table:S6
    try:
        follows_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        follows_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS follows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                follower_user_id TEXT NOT NULL CHECK (length(follower_user_id) = 16),
                following_user_id TEXT NOT NULL CHECK (length(following_user_id) = 16),
                row_created_at TEXT NOT NULL,
                UNIQUE (follower_user_id, following_user_id),
                FOREIGN KEY (follower_user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                FOREIGN KEY (following_user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
        ''')
        follows_table_create_db_connection.commit()
        follows_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '6', 'message' : str(error)}

    # Create "posts" Table:S7
    try:
        posts_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        posts_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL UNIQUE CHECK (length(post_id) = 16),
                user_id TEXT NOT NULL CHECK (length(user_id) = 16),
                post_title TEXT NOT NULL DEFAULT 'Unknown',
                post_body TEXT NOT NULL DEFAULT 'Unknown',
                post_visibility TEXT DEFAULT 'public' CHECK (post_visibility IN ('public', 'followers', 'private')),
                row_created_at TEXT NOT NULL,
                UNIQUE (post_id, user_id),
                FOREIGN KEY (user_id) REFERENCES profiles(user_id) ON DELETE CASCADE
            )
        ''')
        posts_table_create_db_connection.commit()
        posts_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '7', 'message' : str(error)}

    # Create "likes" Table:S8
    try:
        likes_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        likes_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL CHECK (length(post_id) = 16),
                user_id TEXT NOT NULL CHECK (length(user_id) = 16),
                like_status TEXT NOT NULL CHECK (like_status IN ('Like', 'Dislike')),
                row_created_at TEXT NOT NULL,
                UNIQUE (post_id, user_id),
                FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES profiles(user_id) ON DELETE CASCADE
            )
        ''')
        likes_table_create_db_connection.commit()
        likes_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '8', 'message' : str(error)}

    # Create "comments" Table:S9
    try:
        comments_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        comments_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                comment_id TEXT NOT NULL UNIQUE CHECK (length(comment_id) = 16),
                post_id TEXT NOT NULL CHECK (length(post_id) = 16),
                user_id TEXT NOT NULL CHECK (length(user_id) = 16),
                comment_content TEXT NOT NULL,
                row_created_at TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES profiles(user_id) ON DELETE CASCADE
            )
        ''')
        comments_table_create_db_connection.commit()
        comments_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '9', 'message' : str(error)}

    # Create "comment_likes" Table:S10
    try:
        comment_likes_table_create_db_connection = sqlite3.connect(dummy_database_file_path_object)
        comment_likes_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS comment_likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                comment_id TEXT NOT NULL CHECK (length(comment_id) = 16),
                user_id TEXT NOT NULL CHECK (length(user_id) = 16),
                like_status TEXT NOT NULL CHECK (like_status IN ('Like', 'Dislike')),
                row_created_at TEXT NOT NULL,
                UNIQUE (comment_id, user_id),
                FOREIGN KEY (comment_id) REFERENCES comments(comment_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES profiles(user_id) ON DELETE CASCADE
            )
        ''')
        comment_likes_table_create_db_connection.commit()
        comment_likes_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '10', 'message' : str(error)}

    # Return Success:S11
    return {'status' : 'SUCCESS', 'file_name' : 'DB-Table-Create', 'step' : '11', 'message' : 'Tables Created Successfully'}
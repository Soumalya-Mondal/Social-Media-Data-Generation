# Define "db_table_create" Function
def db_table_create(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '2', 'message' : str(error)}

    # Create "users" Table:S3
    try:
        users_table_create_db_connection = sqlite3.connect(database_file_path_object)
        users_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE CHECK (length(user_id) = 8),
                user_email TEXT NOT NULL UNIQUE CHECK (user_email LIKE '%@%'),
                user_password_hash TEXT NOT NULL,
                user_is_verified INTEGER DEFAULT 0,
                user_account_status TEXT DEFAULT 'active' CHECK (user_account_status IN ('active', 'suspended', 'deleted')),
                row_created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                row_updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        users_table_create_db_connection.commit()
        users_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '3', 'message' : str(error)}

    # Create "profiles" Table:S4
    try:
        profiles_table_create_db_connection = sqlite3.connect(database_file_path_object)
        profiles_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL CHECK (length(user_id) = 8),
                user_name TEXT NOT NULL,
                user_first_name TEXT NOT NULL,
                user_last_name TEXT,
                user_age INTEGER NOT NULL CHECK (user_age BETWEEN 18 AND 60),
                user_address TEXT NOT NULL DEFAULT 'Unknown',
                user_city TEXT NOT NULL DEFAULT 'Unknown',
                user_country TEXT NOT NULL DEFAULT 'Unknown',
                bio TEXT,
                row_inserted_at TEXT NOT NULL,
                row_created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                row_updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_profiles_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
        ''')
        profiles_table_create_db_connection.commit()
        profiles_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '4', 'message' : str(error)}

    # Create "post_details" Table:S5
    try:
        post_details_table_create_db_connection = sqlite3.connect(database_file_path_object)
        post_details_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS post_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL UNIQUE CHECK (length(post_id) = 8),
                post_title TEXT NOT NULL,
                post_body TEXT NOT NULL,
                post_inserted_at TEXT NOT NULL
            )
        ''')
        post_details_table_create_db_connection.commit()
        post_details_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '5', 'message' : str(error)}

    # Create "post_to_user_map" Table:S6
    try:
        post_to_user_map_table_create_db_connection = sqlite3.connect(database_file_path_object)
        post_to_user_map_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS post_to_user_map (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL CHECK (length(post_id) = 8),
                user_id TEXT NOT NULL CHECK (length(user_id) = 8),
                row_inserted_at TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES post_details(post_id),
                FOREIGN KEY (user_id) REFERENCES profiles(user_id)
            )
        ''')
        post_to_user_map_table_create_db_connection.commit()
        post_to_user_map_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '6', 'message' : str(error)}

    # Create "post_like_map" Table:S7
    try:
        post_like_map_table_create_db_connection = sqlite3.connect(database_file_path_object)
        post_like_map_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS post_like_map (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL CHECK (length(post_id) = 8),
                user_id TEXT NOT NULL CHECK (length(user_id) = 8),
                like_status TEXT NOT NULL CHECK (like_status IN ('Like', 'DisLiKe')),
                UNIQUE (post_id, user_id),
                FOREIGN KEY (post_id) REFERENCES post_details(post_id),
                FOREIGN KEY (user_id) REFERENCES profiles(user_id)
            )
        ''')
        post_like_map_table_create_db_connection.commit()
        post_like_map_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '7', 'message' : str(error)}

    # Return Success:S8
    return {'status' : 'SUCCESS', 'file_name' : 'DB-Table-Create', 'step' : '8', 'message' : 'Table Created Successfully'}
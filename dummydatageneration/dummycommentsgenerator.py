# Define "dummy_comments_generator" Function
def dummy_comments_generator(database_file_path: str, comment_count: int) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        from faker import Faker
        import sqlite3
        import secrets
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '2', 'message' : str(error)}

    # Creating Faker Object:S3
    try:
        faker_object = Faker()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '3', 'message' : str(error)}

    # Fetching All Post IDs From "posts" Table:S4
    try:
        fetch_post_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_post_id_db_cursor = fetch_post_id_db_connection.cursor()
        fetch_post_id_db_cursor.execute('SELECT post_id FROM posts')
        post_id_list = [post_id_row[0] for post_id_row in fetch_post_id_db_cursor.fetchall()]
        fetch_post_id_db_connection.close()

        if not post_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '4', 'message' : 'No Posts Found In "posts" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '4', 'message' : str(error)}

    # Fetching All User IDs From "users" Table:S5
    try:
        fetch_user_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_user_id_db_cursor = fetch_user_id_db_connection.cursor()
        fetch_user_id_db_cursor.execute('SELECT user_id FROM users')
        user_id_list = [user_id_row[0] for user_id_row in fetch_user_id_db_cursor.fetchall()]
        fetch_user_id_db_connection.close()

        if not user_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '5', 'message' : 'No Users Found In "users" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '5', 'message' : str(error)}

    # Generating Random Comment Data And Inserting Into "comments" Table:S6
    try:
        dummy_comments_generator_db_connection = sqlite3.connect(database_file_path_object)
        dummy_comments_generator_db_cursor = dummy_comments_generator_db_connection.cursor()

        for _ in range(comment_count):
            dummy_comments_generator_db_cursor.execute('''
                INSERT INTO comments (
                    post_id,
                    user_id,
                    comment_content,
                    row_created_at
                ) VALUES (?, ?, ?, ?)
            ''', (
                secrets.choice(post_id_list),
                secrets.choice(user_id_list),
                faker_object.text(max_nb_chars = 300),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))

        dummy_comments_generator_db_connection.commit()
        dummy_comments_generator_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Comments-Generator', 'step' : '5', 'message' : str(error)}

    # Return Success:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Dummy-Comments-Generator', 'step' : '7', 'message' : f'{comment_count} Comment(s) Generated And Inserted Successfully'}

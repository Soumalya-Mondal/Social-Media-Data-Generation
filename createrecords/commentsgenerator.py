# Define "comments_generator" Function
def comments_generator(dummy_database_file_path: str, comment_count: int) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        from faker import Faker
        import sqlite3
        import secrets
        import string
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '2', 'message' : str(error)}

    # Creating Faker Object:S3
    try:
        faker_object = Faker()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '3', 'message' : str(error)}

    # Fetching All Post IDs From "posts" Table:S4
    try:
        fetch_post_id_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_post_id_db_cursor = fetch_post_id_db_connection.cursor()
        fetch_post_id_db_cursor.execute('SELECT post_id FROM posts')
        post_id_list = [post_id_row[0] for post_id_row in fetch_post_id_db_cursor.fetchall()]
        fetch_post_id_db_connection.close()
        if not post_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '4', 'message' : 'No Posts Found In "posts" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '4', 'message' : str(error)}

    # Fetching All User IDs From "users" Table:S5
    try:
        fetch_user_id_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_user_id_db_cursor = fetch_user_id_db_connection.cursor()
        fetch_user_id_db_cursor.execute('SELECT user_id FROM users')
        user_id_list = [user_id_row[0] for user_id_row in fetch_user_id_db_cursor.fetchall()]
        fetch_user_id_db_connection.close()
        if not user_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '5', 'message' : 'No Users Found In "users" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '5', 'message' : str(error)}

    # Generating Random Comment Data And Inserting Into "comments" Table:S6
    try:
        comments_generator_db_connection = sqlite3.connect(dummy_database_file_path_object)
        comments_generator_db_cursor = comments_generator_db_connection.cursor()
        for _ in range(comment_count):
            while True:
                generated_comment_id = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(16))
                comments_generator_db_cursor.execute('SELECT 1 FROM comments WHERE comment_id = ?', (generated_comment_id,))
                if comments_generator_db_cursor.fetchone() is None:
                    break
            comments_generator_db_cursor.execute('''
                INSERT INTO comments (
                    comment_id,
                    post_id,
                    user_id,
                    comment_content,
                    row_created_at
                ) VALUES (?, ?, ?, ?, ?)
            ''', (
                generated_comment_id,
                secrets.choice(post_id_list),
                secrets.choice(user_id_list),
                faker_object.text(max_nb_chars = 300),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        comments_generator_db_connection.commit()
        comments_generator_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '6', 'message' : str(error)}

    # Deleting "post_id_list" And "user_id_list" To Free Up Memory:S7
    try:
        del post_id_list
        del user_id_list
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comments-Generator', 'step' : '7', 'message' : str(error)}

    # Return Success:S8
    return {'status' : 'SUCCESS', 'file_name' : 'Comments-Generator', 'step' : '8', 'message' : f'{comment_count} Comment(s) Generated And Inserted Successfully'}

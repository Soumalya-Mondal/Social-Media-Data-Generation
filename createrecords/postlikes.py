# Define "post_likes" Function
def post_likes(dummy_database_file_path: str, post_likes_count: int) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
        import secrets
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '2', 'message' : str(error)}

    # Fetching All Post IDs From "posts" Table:S3
    try:
        fetch_post_id_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_post_id_db_cursor = fetch_post_id_db_connection.cursor()
        fetch_post_id_db_cursor.execute('SELECT post_id FROM posts')
        post_id_list = [post_id_row[0] for post_id_row in fetch_post_id_db_cursor.fetchall()]
        fetch_post_id_db_connection.close()
        if not post_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '3', 'message' : 'No Posts Found In "posts" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '3', 'message' : str(error)}

    # Fetching All User IDs From "users" Table:S4
    try:
        fetch_user_id_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_user_id_db_cursor = fetch_user_id_db_connection.cursor()
        fetch_user_id_db_cursor.execute('SELECT user_id FROM users')
        user_id_list = [user_id_row[0] for user_id_row in fetch_user_id_db_cursor.fetchall()]
        fetch_user_id_db_connection.close()
        if not user_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '4', 'message' : 'No Users Found In "users" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '4', 'message' : str(error)}

    # Generating Maximum Unique Random Post Like Data Into "likes" Table:S5
    try:
        post_likes_insert_db_connection = sqlite3.connect(dummy_database_file_path_object)
        post_likes_insert_db_cursor = post_likes_insert_db_connection.cursor()
        existing_like_rows = post_likes_insert_db_cursor.execute('SELECT post_id, user_id FROM likes').fetchall()
        used_like_pair_set = set(existing_like_rows)
        inserted_like_count = 0
        while inserted_like_count < min(post_likes_count, len(post_id_list) * len(user_id_list)):
            selected_like_pair = (secrets.choice(post_id_list), secrets.choice(user_id_list))
            if selected_like_pair in used_like_pair_set:
                continue
            used_like_pair_set.add(selected_like_pair)
            post_likes_insert_db_cursor.execute('''
                INSERT INTO likes (
                    post_id,
                    user_id,
                    like_status,
                    row_created_at
                ) VALUES (?, ?, ?, ?)
            ''', (
                selected_like_pair[0],
                selected_like_pair[1],
                secrets.choice(['Like', 'Dislike']),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
            inserted_like_count += 1
        post_likes_insert_db_connection.commit()
        post_likes_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '5', 'message' : str(error)}

    # Deleting "post_id_list" And "user_id_list" To Free Up Memory:S6
    try:
        del post_id_list
        del user_id_list
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Likes', 'step' : '6', 'message' : str(error)}

    # Return Success:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Post-Likes', 'step' : '7', 'message' : f'{inserted_like_count} Post Like(s) Generated And Inserted Successfully'}
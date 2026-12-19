# Define "comment_likes_generator" Function
def comment_likes_generator(database_file_path: str, comment_likes_count: int) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
        import secrets
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '2', 'message' : str(error)}

    # Fetching All Comment IDs From "comments" Table:S3
    try:
        fetch_comment_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_comment_id_db_cursor = fetch_comment_id_db_connection.cursor()
        fetch_comment_id_db_cursor.execute('SELECT comment_id FROM comments')
        comment_id_list = [comment_id_row[0] for comment_id_row in fetch_comment_id_db_cursor.fetchall()]
        fetch_comment_id_db_connection.close()
        if not comment_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '3', 'message' : 'No Comments Found In "comments" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '3', 'message' : str(error)}

    # Fetching All User IDs From "users" Table:S4
    try:
        fetch_user_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_user_id_db_cursor = fetch_user_id_db_connection.cursor()
        fetch_user_id_db_cursor.execute('SELECT user_id FROM users')
        user_id_list = [user_id_row[0] for user_id_row in fetch_user_id_db_cursor.fetchall()]
        fetch_user_id_db_connection.close()
        if not user_id_list:
            return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '4', 'message' : 'No Users Found In "users" Table'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '4', 'message' : str(error)}

    # Generating Maximum Unique Random Comment Like Data Into "comment_likes" Table:S5
    try:
        comment_likes_insert_db_connection = sqlite3.connect(database_file_path_object)
        comment_likes_insert_db_cursor = comment_likes_insert_db_connection.cursor()
        existing_comment_like_rows = comment_likes_insert_db_cursor.execute('SELECT comment_id, user_id FROM comment_likes').fetchall()
        used_comment_like_pair_set = set(existing_comment_like_rows)
        inserted_comment_like_count = 0
        while inserted_comment_like_count < min(comment_likes_count, len(comment_id_list) * len(user_id_list)):
            selected_comment_like_pair = (secrets.choice(comment_id_list), secrets.choice(user_id_list))
            if selected_comment_like_pair in used_comment_like_pair_set:
                continue
            used_comment_like_pair_set.add(selected_comment_like_pair)
            comment_likes_insert_db_cursor.execute('''
                INSERT INTO comment_likes (
                    comment_id,
                    user_id,
                    like_status,
                    row_created_at
                ) VALUES (?, ?, ?, ?)
            ''', (
                selected_comment_like_pair[0],
                selected_comment_like_pair[1],
                secrets.choice(['Like', 'Dislike']),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
            inserted_comment_like_count += 1
        comment_likes_insert_db_connection.commit()
        comment_likes_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '5', 'message' : str(error)}

    # Deleting "comment_id_list" And "user_id_list" To Free Up Memory:S6
    try:
        del comment_id_list
        del user_id_list
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Comment-Likes-Generator', 'step' : '6', 'message' : str(error)}

    # Return Success:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Comment-Likes-Generator', 'step' : '7', 'message' : f'{inserted_comment_like_count} Comment Like(s) Generated And Inserted Successfully'}

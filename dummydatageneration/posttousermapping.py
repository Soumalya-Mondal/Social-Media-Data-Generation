# Define "post_to_user_mapping" Function
def post_to_user_mapping(database_file_path: str) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
        import secrets
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '2', 'message' : str(error)}

    # Fetching All User IDs From "user_details" Table:S3
    try:
        fetch_user_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_user_id_db_cursor = fetch_user_id_db_connection.cursor()
        fetch_user_id_db_cursor.execute('SELECT user_id FROM user_details')
        user_id_list = [user_id_row[0] for user_id_row in fetch_user_id_db_cursor.fetchall()]
        fetch_user_id_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '3', 'message' : str(error)}

    # Fetching All Post IDs From "post_details" Table:S4
    try:
        fetch_post_id_db_connection = sqlite3.connect(database_file_path_object)
        fetch_post_id_db_cursor = fetch_post_id_db_connection.cursor()
        fetch_post_id_db_cursor.execute('SELECT post_id FROM post_details')
        post_id_list = [post_id_row[0] for post_id_row in fetch_post_id_db_cursor.fetchall()]
        fetch_post_id_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '4', 'message' : str(error)}

    # Creating Random Post-To-User Mapping Dictionary:S5
    try:
        post_to_user_mapping_dict = {post_id : secrets.choice(user_id_list) for post_id in post_id_list}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '5', 'message' : str(error)}

    # Inserting Post-To-User Mapping Into "post_to_user_map" Table:S6
    try:
        post_to_user_map_insert_db_connection = sqlite3.connect(database_file_path_object)
        post_to_user_map_insert_db_cursor = post_to_user_map_insert_db_connection.cursor()
        for post_id, user_id in post_to_user_mapping_dict.items():
            post_to_user_map_insert_db_cursor.execute('''
                INSERT INTO post_to_user_map (
                    post_id,
                    user_id,
                    row_inserted_at
                ) VALUES (?, ?, ?)
            ''', (
                post_id,
                user_id,
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        post_to_user_map_insert_db_connection.commit()
        post_to_user_map_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '6', 'message' : str(error)}

    # Deleting Mapping Dictionary And Garbage Collection:S7
    try:
        del post_to_user_mapping_dict
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-To-User-Generator', 'step' : '7', 'message' : str(error)}

    # Return Success:S8
    return {'status' : 'SUCCESS', 'file_name' : 'Post-To-User-Generator', 'step' : '8', 'message' : 'Post-To-User Mapping Inserted Successfully'}
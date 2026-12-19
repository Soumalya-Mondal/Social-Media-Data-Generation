# Define "followers_generation" Function
def followers_generation(dummy_database_file_path: str, followers_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
        import secrets
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Followers-Generation', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Followers-Generation', 'step' : '2', 'message' : str(error)}

    # Fetching All "user_id" From "users" Table:S3
    try:
        fetch_users_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_users_db_cursor = fetch_users_db_connection.cursor()
        fetch_users_db_cursor.execute('SELECT user_id FROM users')
        fetched_user_id_list = [row[0] for row in fetch_users_db_cursor.fetchall()]
        fetch_users_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Followers-Generation', 'step' : '3', 'message' : str(error)}

    # Generating Random Follow Relationships And Inserting Into "follows" Table:S4
    try:
        followers_generation_db_connection = sqlite3.connect(dummy_database_file_path_object)
        followers_generation_db_cursor = followers_generation_db_connection.cursor()
        generated_follow_pair_set = set()
        for _ in range(followers_count):
            # Selecting Random Follower User
            follower_user_id = secrets.choice(fetched_user_id_list)
            # Excluding Follower User From Following User List To Prevent Self-Follow
            available_following_user_id_list = [user_id for user_id in fetched_user_id_list if user_id != follower_user_id]
            # Skipping Iteration If No Following User Available
            if not available_following_user_id_list:
                continue
            # Creating Follow Pair Using Follower And Random Following User
            follow_pair = (follower_user_id, secrets.choice(available_following_user_id_list))
            # Skipping Iteration If Follow Pair Already Generated
            if follow_pair in generated_follow_pair_set:
                continue
            # Adding Follow Pair To Generated Set
            generated_follow_pair_set.add(follow_pair)
            followers_generation_db_cursor.execute('''
                INSERT INTO follows (
                    follower_user_id,
                    following_user_id,
                    row_created_at
                ) VALUES (?, ?, ?)
            ''', (
                follow_pair[0],
                follow_pair[1],
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        followers_generation_db_connection.commit()
        followers_generation_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Followers-Generation', 'step' : '4', 'message' : str(error)}

    # Deleting "fetched_user_id_list" And "generated_follow_pair_set" To Free Up Memory:S5
    try:
        generated_follower_count = len(generated_follow_pair_set)
        del fetched_user_id_list
        del generated_follow_pair_set
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Followers-Generation', 'step' : '5', 'message' : str(error)}

    # Return Success:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Followers-Generation', 'step' : '6', 'message' : f'{generated_follower_count} Follower(s) Generated And Inserted Successfully'}

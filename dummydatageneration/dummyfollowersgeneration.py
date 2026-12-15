# Define "dummy_followers_generation" Function
def dummy_followers_generation(database_file_path: str, followers_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
        import secrets
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Followers-Generation', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Followers-Generation', 'step' : '2', 'message' : str(error)}

    # Fetching All user_ids From "users" Table:S3
    try:
        fetch_users_db_connection = sqlite3.connect(database_file_path_object)
        fetch_users_db_cursor = fetch_users_db_connection.cursor()
        fetch_users_db_cursor.execute('SELECT user_id FROM users')
        fetched_user_id_list = [row[0] for row in fetch_users_db_cursor.fetchall()]
        fetch_users_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Followers-Generation', 'step' : '3', 'message' : str(error)}

    # Generating Random Follow Relationships And Inserting Into "follows" Table:S4
    try:
        dummy_followers_generation_db_connection = sqlite3.connect(database_file_path_object)
        dummy_followers_generation_db_cursor = dummy_followers_generation_db_connection.cursor()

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

            dummy_followers_generation_db_cursor.execute('''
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

        dummy_followers_generation_db_connection.commit()
        dummy_followers_generation_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Followers-Generation', 'step' : '4', 'message' : str(error)}

    # Return Success:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Dummy-Followers-Generation', 'step' : '5', 'message' : f'{len(generated_follow_pair_set)} Follower(s) Generated And Inserted Successfully'}

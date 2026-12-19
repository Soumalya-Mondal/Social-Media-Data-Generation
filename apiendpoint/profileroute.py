# Define "profile_route_function" Function
def profile_route_function(database_file_path: str, user_id: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching User Profile Names:S3
    try:
        profile_route_function_db_connection = sqlite3.connect(database_file_path_object)
        profile_route_function_db_cursor = profile_route_function_db_connection.cursor()
        profile_name_rows = profile_route_function_db_cursor.execute('''
            SELECT
                p.user_first_name,
                p.user_last_name,
                p.user_bio,
                p.user_country_code,
                p.user_city_code
            FROM users AS u
            JOIN profiles AS p ON p.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching User Activity Counts Including Post Count:S4
    try:
        profile_activity_db_connection = sqlite3.connect(database_file_path_object)
        profile_activity_db_cursor = profile_activity_db_connection.cursor()
        activity_count_row = profile_activity_db_cursor.execute('''
            SELECT
                (SELECT COUNT(*) FROM likes WHERE user_id = ? AND like_status = 'Like') AS total_likes,
                (SELECT COUNT(*) FROM likes WHERE user_id = ? AND like_status = 'Dislike') AS total_dislikes,
                (SELECT COUNT(*) FROM comments WHERE user_id = ?) AS total_comments,
                (SELECT COUNT(*) FROM posts WHERE user_id = ?) AS post_count
        ''', (user_id, user_id, user_id, user_id)).fetchone()
        profile_activity_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '4', 'message' : str(error)}

    # Connecting To Database And Fetching User Following And Followed Count:S5
    try:
        profile_following_db_connection = sqlite3.connect(database_file_path_object)
        profile_following_db_cursor = profile_following_db_connection.cursor()
        following_count_row = profile_following_db_cursor.execute('''
            SELECT
                SUM(CASE WHEN follower_user_id = ? THEN 1 ELSE 0 END) AS following_count,
                SUM(CASE WHEN following_user_id = ? THEN 1 ELSE 0 END) AS followed_count
            FROM follows
            WHERE follower_user_id = ? OR following_user_id = ?
        ''', (user_id, user_id, user_id, user_id)).fetchone()
        profile_following_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '5', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S6
    try:
        # Building Profile Route Response
        profile_route_function_response_data = {
            'user_first_name' : str(profile_name_rows[0][0] or 'Unknown') if profile_name_rows else 'Unknown',
            'user_last_name' : str(profile_name_rows[0][1] or 'Unknown') if profile_name_rows else 'Unknown',
            'user_bio' : str(profile_name_rows[0][2] or 'Unknown') if profile_name_rows else 'Unknown',
            'country_code' : str(profile_name_rows[0][3] or 'Unknown') if profile_name_rows else 'Unknown',
            'city_code' : str(profile_name_rows[0][4] or 'Unknown') if profile_name_rows else 'Unknown',
            'post_counts' : int(activity_count_row[3] or 0),
            'like_counts' : int(activity_count_row[0] or 0),
            'dislike_counts' : int(activity_count_row[1] or 0),
            'comment_counts' : int(activity_count_row[2] or 0),
            'following_counts' : int(following_count_row[0] or 0),
            'followed_counts' : int(following_count_row[1] or 0)
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '6', 'message' : str(error)}

    # Returning JSON Response:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Profile-Route-Function', 'step' : '7', 'message' : profile_route_function_response_data}
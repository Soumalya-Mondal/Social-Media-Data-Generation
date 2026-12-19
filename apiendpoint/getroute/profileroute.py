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

    # Connecting To Database And Fetching User Following Count:S5
    try:
        profile_following_db_connection = sqlite3.connect(database_file_path_object)
        profile_following_db_cursor = profile_following_db_connection.cursor()
        following_count_row = profile_following_db_cursor.execute('''
            SELECT COUNT(*) AS following_count
            FROM follows
            WHERE follower_user_id = ?
        ''', (user_id,)).fetchone()
        profile_following_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '5', 'message' : str(error)}

    # Connecting To Database And Fetching User Post IDs:S6
    try:
        profile_post_ids_db_connection = sqlite3.connect(database_file_path_object)
        profile_post_ids_db_cursor = profile_post_ids_db_connection.cursor()
        post_id_rows = profile_post_ids_db_cursor.execute('''
            SELECT DISTINCT p.post_id
            FROM users AS u
            LEFT JOIN posts AS p ON p.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_post_ids_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '6', 'message' : str(error)}

    # Connecting To Database And Fetching User Comment IDs:S7
    try:
        profile_comment_ids_db_connection = sqlite3.connect(database_file_path_object)
        profile_comment_ids_db_cursor = profile_comment_ids_db_connection.cursor()
        comment_id_rows = profile_comment_ids_db_cursor.execute('''
            SELECT DISTINCT c.comment_id
            FROM users AS u
            LEFT JOIN comments AS c ON c.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_comment_ids_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '7', 'message' : str(error)}

    # Connecting To Database And Fetching User Following IDs:S8
    try:
        profile_following_ids_db_connection = sqlite3.connect(database_file_path_object)
        profile_following_ids_db_cursor = profile_following_ids_db_connection.cursor()
        following_id_rows = profile_following_ids_db_cursor.execute('''
            SELECT DISTINCT f.following_user_id
            FROM users AS u
            LEFT JOIN follows AS f ON f.follower_user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_following_ids_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '8', 'message' : str(error)}

    # Connecting To Database And Fetching User Liked And Disliked Post IDs:S9
    try:
        profile_like_post_ids_db_connection = sqlite3.connect(database_file_path_object)
        profile_like_post_ids_db_cursor = profile_like_post_ids_db_connection.cursor()
        like_post_id_rows = profile_like_post_ids_db_cursor.execute('''
            SELECT DISTINCT l.post_id, l.like_status
            FROM users AS u
            LEFT JOIN likes AS l ON l.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_like_post_ids_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '9', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S10
    try:
        # Building Profile Route Response
        profile_route_function_response_data = {
            'user_first_name' : str(profile_name_rows[0][0] or 'Unknown') if profile_name_rows else 'Unknown',
            'user_last_name' : str(profile_name_rows[0][1] or 'Unknown') if profile_name_rows else 'Unknown',
            'country_code' : str(profile_name_rows[0][2] or 'Unknown') if profile_name_rows else 'Unknown',
            'city_code' : str(profile_name_rows[0][3] or 'Unknown') if profile_name_rows else 'Unknown',
            'post_counts' : int(activity_count_row[3] or 0),
            'post_ids' : [str(post_id_row[0]) for post_id_row in post_id_rows if post_id_row[0] is not None],
            'like_counts' : int(activity_count_row[0] or 0),
            'liked_post_ids' : [str(like_post_id_row[0]) for like_post_id_row in like_post_id_rows if like_post_id_row[0] is not None and like_post_id_row[1] == 'Like'],
            'dislike_counts' : int(activity_count_row[1] or 0),
            'disliked_post_ids' : [str(like_post_id_row[0]) for like_post_id_row in like_post_id_rows if like_post_id_row[0] is not None and like_post_id_row[1] == 'Dislike'],
            'comment_counts' : int(activity_count_row[2] or 0),
            'comment_ids' : [str(comment_id_row[0]) for comment_id_row in comment_id_rows if comment_id_row[0] is not None],
            'following_counts' : int(following_count_row[0] or 0),
            'following_ids' : [str(following_id_row[0]) for following_id_row in following_id_rows if following_id_row[0] is not None]
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '10', 'message' : str(error)}

    # Returning JSON Response:S11
    return {'status' : 'SUCCESS', 'file_name' : 'Profile-Route-Function', 'step' : '11', 'message' : profile_route_function_response_data}

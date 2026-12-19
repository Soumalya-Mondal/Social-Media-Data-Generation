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

    # Connecting To Database And Fetching User Profile And Posts:S3
    try:
        profile_route_function_db_connection = sqlite3.connect(database_file_path_object)
        profile_route_function_db_cursor = profile_route_function_db_connection.cursor()
        profile_and_posts_rows = profile_route_function_db_cursor.execute('''
            SELECT
                p.user_first_name,
                p.user_last_name,
                po.post_title,
                po.post_body
            FROM users AS u
            JOIN profiles AS p ON p.user_id = u.user_id
            LEFT JOIN posts AS po ON po.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        profile_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching User Activity Counts:S4
    try:
        profile_activity_db_connection = sqlite3.connect(database_file_path_object)
        profile_activity_db_cursor = profile_activity_db_connection.cursor()
        activity_count_row = profile_activity_db_cursor.execute('''
            SELECT
                (SELECT COUNT(*) FROM likes WHERE user_id = ?) AS total_likes,
                (SELECT COUNT(*) FROM comments WHERE user_id = ?) AS total_comments
        ''', (user_id, user_id)).fetchone()
        profile_activity_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '4', 'message' : str(error)}

    # Connecting To Database And Fetching User Following Details:S5
    try:
        profile_following_db_connection = sqlite3.connect(database_file_path_object)
        profile_following_db_cursor = profile_following_db_connection.cursor()
        following_rows = profile_following_db_cursor.execute('''
            SELECT
                f.following_user_id,
                p.user_first_name,
                p.user_last_name
            FROM follows AS f
            JOIN profiles AS p ON p.user_id = f.following_user_id
            WHERE f.follower_user_id = ?
        ''', (user_id,)).fetchall()
        profile_following_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '5', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S6
    try:
        # Building Profile Route Response
        if not profile_and_posts_rows:
            profile_user_first_name = 'Unknown'
            profile_user_last_name = 'Unknown'
            profile_user_posts = []
        else:
            # Generating Post Response
            profile_user_first_name = str(profile_and_posts_rows[0][0] or 'Unknown')
            profile_user_last_name = str(profile_and_posts_rows[0][1] or 'Unknown')
            profile_user_posts = [
                {
                    'post_title' : str(profile_and_post_row[2] or 'Unknown'),
                    'post_body' : str(profile_and_post_row[3] or 'Unknown')
                }
                for profile_and_post_row in profile_and_posts_rows
                if profile_and_post_row[2] is not None or profile_and_post_row[3] is not None
            ]

        # Generating Following Response
        profile_following_list = [
            f"{(following_row[1] or 'Unknown').title()} {(following_row[2] or 'Unknown').title()}"
            for following_row in following_rows
        ]

        profile_route_function_response_data = {
            'user_first_name' : profile_user_first_name,
            'user_last_name' : profile_user_last_name,
            'posts' : profile_user_posts,
            'total_likes' : int(activity_count_row[0] or 0),
            'total_comments' : int(activity_count_row[1] or 0),
            'following' : profile_following_list
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Profile-Route-Function', 'step' : '6', 'message' : str(error)}

    # Returning JSON Response:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Profile-Route-Function', 'step' : '7', 'message' : profile_route_function_response_data}

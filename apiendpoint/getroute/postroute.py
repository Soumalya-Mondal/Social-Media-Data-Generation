# Define "post_route_function" Function
def post_route_function(database_file_path: str, post_id: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching Post Details:S3
    try:
        post_route_function_db_connection = sqlite3.connect(database_file_path_object)
        post_route_function_db_cursor = post_route_function_db_connection.cursor()
        post_detail_row = post_route_function_db_cursor.execute('''
            SELECT
                p.post_title,
                p.post_body,
                (
                    SELECT COUNT(*)
                    FROM likes AS l
                    WHERE l.post_id = p.post_id
                    AND l.like_status = 'Like'
                ) AS likes_count,
                (
                    SELECT COUNT(*)
                    FROM likes AS l
                    WHERE l.post_id = p.post_id
                    AND l.like_status = 'Dislike'
                ) AS dislikes_count
            FROM posts AS p
            WHERE p.post_id = ?
        ''', (post_id,)).fetchone()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching Post Comments:S4
    try:
        post_comments_rows = post_route_function_db_cursor.execute('''
            SELECT
                pr.user_first_name,
                pr.user_last_name,
                c.comment_content
            FROM comments AS c
            JOIN profiles AS pr ON pr.user_id = c.user_id
            WHERE c.post_id = ?
        ''', (post_id,)).fetchall()
        post_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '4', 'message' : str(error)}

    # Connecting To Database And Fetching Like/Dislike User IDs For Post:S5
    try:
        post_likes_db_connection = sqlite3.connect(database_file_path_object)
        post_likes_db_cursor = post_likes_db_connection.cursor()
        post_likes_rows = post_likes_db_cursor.execute('''
            SELECT
                l.user_id,
                l.like_status
            FROM posts AS p
            LEFT JOIN likes AS l ON l.post_id = p.post_id
            LEFT JOIN users AS u ON u.user_id = l.user_id
            WHERE p.post_id = ?
        ''', (post_id,)).fetchall()
        post_likes_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '5', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S6
    try:
        # Building Post Comments List
        post_comments_list = []
        for post_comment_row in post_comments_rows:
            post_comments_list.append({
                'user_name' : f"{(post_comment_row[0] or 'Unknown').title()} {(post_comment_row[1] or 'Unknown').title()}",
                'comment' : str(post_comment_row[2] or 'Unknown')
            })

        # Building Like And Dislike User IDs Lists
        liked_user_ids = []
        disliked_user_ids = []
        for post_likes_row in post_likes_rows:
            like_user_id = post_likes_row[0]
            like_status = post_likes_row[1]
            if like_user_id is None or like_status is None:
                continue
            if like_status == 'Like':
                liked_user_ids.append(str(like_user_id))
            elif like_status == 'Dislike':
                disliked_user_ids.append(str(like_user_id))

        # Building Post Route Response
        if not post_detail_row:
            post_route_function_response_data = {
                'post_title' : 'Unknown',
                'post_body' : 'Unknown',
                'like_counts' : 0,
                'liked_user_ids' : liked_user_ids,
                'dislike_counts' : 0,
                'disliked_user_ids' : disliked_user_ids,
                'post_comments' : post_comments_list
            }
        else:
            post_route_function_response_data = {
                'post_title' : str(post_detail_row[0] or 'Unknown'),
                'post_body' : str(post_detail_row[1] or 'Unknown'),
                'like_counts' : int(post_detail_row[2] or 0),
                'liked_user_ids' : liked_user_ids,
                'dislike_counts' : int(post_detail_row[3] or 0),
                'disliked_user_ids' : disliked_user_ids,
                'post_comments' : post_comments_list
            }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '6', 'message' : str(error)}

    # Returning JSON Response:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Post-Route-Function', 'step' : '7', 'message' : post_route_function_response_data}

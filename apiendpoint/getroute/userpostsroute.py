# Define "user_posts_route_function" Function
def user_posts_route_function(database_file_path: str, user_id: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching Post Details For User:S3
    try:
        user_posts_route_function_db_connection = sqlite3.connect(database_file_path_object)
        user_posts_route_function_db_cursor = user_posts_route_function_db_connection.cursor()
        post_detail_rows = user_posts_route_function_db_cursor.execute('''
            SELECT
                p.post_id,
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
                ) AS dislikes_count,
                (
                    SELECT COUNT(*)
                    FROM comments AS c
                    WHERE c.post_id = p.post_id
                ) AS comments_count
            FROM posts AS p
            WHERE p.user_id = ?
        ''', (user_id,)).fetchall()
        user_posts_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching Comment IDs For User Posts:S4
    try:
        user_posts_comments_db_connection = sqlite3.connect(database_file_path_object)
        user_posts_comments_db_cursor = user_posts_comments_db_connection.cursor()
        post_comments_rows = user_posts_comments_db_cursor.execute('''
            SELECT
                p.post_id,
                c.comment_id
            FROM posts AS p
            LEFT JOIN comments AS c ON c.post_id = p.post_id
            WHERE p.user_id = ?
        ''', (user_id,)).fetchall()
        user_posts_comments_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '4', 'message' : str(error)}

    # Connecting To Database And Fetching Like/Dislike User IDs For User Posts:S5
    try:
        user_posts_likes_db_connection = sqlite3.connect(database_file_path_object)
        user_posts_likes_db_cursor = user_posts_likes_db_connection.cursor()
        post_likes_rows = user_posts_likes_db_cursor.execute('''
            SELECT
                p.post_id,
                l.user_id,
                l.like_status
            FROM posts AS p
            LEFT JOIN likes AS l ON l.post_id = p.post_id
            LEFT JOIN users AS u ON u.user_id = l.user_id
            WHERE p.user_id = ?
        ''', (user_id,)).fetchall()
        user_posts_likes_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '5', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S6
    try:
        # Building Post Comment IDs Mapping
        post_comment_ids_mapping = {}
        for post_comments_row in post_comments_rows:
            post_id = str(post_comments_row[0] or 'Unknown')
            comment_id = post_comments_row[1]
            if post_id not in post_comment_ids_mapping:
                post_comment_ids_mapping[post_id] = []
            if comment_id is not None:
                post_comment_ids_mapping[post_id].append(str(comment_id))

        # Building Post Like And Dislike User IDs Mapping
        post_liked_user_ids_mapping = {}
        post_disliked_user_ids_mapping = {}
        for post_likes_row in post_likes_rows:
            post_id = str(post_likes_row[0] or 'Unknown')
            like_user_id = post_likes_row[1]
            like_status = post_likes_row[2]
            if like_user_id is None or like_status is None:
                continue
            if like_status == 'Like':
                if post_id not in post_liked_user_ids_mapping:
                    post_liked_user_ids_mapping[post_id] = []
                post_liked_user_ids_mapping[post_id].append(str(like_user_id))
            elif like_status == 'Dislike':
                if post_id not in post_disliked_user_ids_mapping:
                    post_disliked_user_ids_mapping[post_id] = []
                post_disliked_user_ids_mapping[post_id].append(str(like_user_id))

        # Building User Posts Route Response
        user_posts_list = []
        for post_detail_row in post_detail_rows:
            user_posts_list.append({
                'post_id' : str(post_detail_row[0] or 'Unknown'),
                'post_title' : str(post_detail_row[1] or 'Unknown'),
                'post_body' : str(post_detail_row[2] or 'Unknown'),
                'like_counts' : int(post_detail_row[3] or 0),
                'liked_user_ids' : post_liked_user_ids_mapping.get(str(post_detail_row[0] or 'Unknown'), []),
                'dislike_counts' : int(post_detail_row[4] or 0),
                'disliked_user_ids' : post_disliked_user_ids_mapping.get(str(post_detail_row[0] or 'Unknown'), []),
                'comment_counts' : int(post_detail_row[5] or 0),
                'comment_ids' : post_comment_ids_mapping.get(str(post_detail_row[0] or 'Unknown'), [])
            })
        user_posts_route_function_response_data = {'records' : user_posts_list}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '6', 'message' : str(error)}

    # Returning JSON Response:S7
    return {'status' : 'SUCCESS', 'file_name' : 'User-Posts-Route-Function', 'step' : '7', 'message' : user_posts_route_function_response_data}

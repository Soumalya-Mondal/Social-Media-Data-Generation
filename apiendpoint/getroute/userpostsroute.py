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

    # Reconstructing Database Result And Building Response Data:S4
    try:
        # Building User Posts Route Response
        user_posts_list = []
        for post_detail_row in post_detail_rows:
            user_posts_list.append({
                'post_id' : str(post_detail_row[0] or 'Unknown'),
                'post_title' : str(post_detail_row[1] or 'Unknown'),
                'post_body' : str(post_detail_row[2] or 'Unknown'),
                'likes_count' : int(post_detail_row[3] or 0),
                'dislikes_count' : int(post_detail_row[4] or 0),
                'comments_count' : int(post_detail_row[5] or 0)
            })
        user_posts_route_function_response_data = {'records' : user_posts_list}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'User-Posts-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'User-Posts-Route-Function', 'step' : '5', 'message' : user_posts_route_function_response_data}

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
                pr.user_first_name,
                pr.user_last_name,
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
            JOIN profiles AS pr ON pr.user_id = p.user_id
            WHERE p.post_id = ?
        ''', (post_id,)).fetchone()
        post_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '3', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S4
    try:
        # Building Post Route Response
        if not post_detail_row:
            post_route_function_response_data = {
                'author' : 'Unknown',
                'post_title' : 'Unknown',
                'post_body' : 'Unknown',
                'likes_count' : 0,
                'dislikes_count' : 0,
                'comments_count' : 0
            }
        else:
            post_route_function_response_data = {
                'author' : f"{(post_detail_row[0] or 'Unknown').title()} {(post_detail_row[1] or 'Unknown').title()}",
                'post_title' : str(post_detail_row[2] or 'Unknown'),
                'post_body' : str(post_detail_row[3] or 'Unknown'),
                'likes_count' : int(post_detail_row[4] or 0),
                'dislikes_count' : int(post_detail_row[5] or 0),
                'comments_count' : int(post_detail_row[6] or 0)
            }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Post-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Post-Route-Function', 'step' : '5', 'message' : post_route_function_response_data}
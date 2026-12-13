# Define "posts_api_endpoint" Function
def posts_api_endpoint(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import json
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object & Checking Database File Existence:S2
    try:
        database_file_path_object = Path(database_file_path)
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Posts-API-Endpoint', 'step' : '2', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '2', 'message' : str(error)}

    # Fetching Post Details From "post_details" Table:S3
    try:
        posts_api_endpoint_db_connection = sqlite3.connect(database_file_path_object)
        posts_api_endpoint_db_cursor = posts_api_endpoint_db_connection.cursor()
        posts_api_endpoint_db_cursor.execute('''
            SELECT post_id, post_title, post_body
            FROM post_details
            ORDER BY RANDOM()
            LIMIT 100
        ''')
        posts_api_endpoint_rows = posts_api_endpoint_db_cursor.fetchall()
        posts_api_endpoint_post_id_list = [posts_api_endpoint_row[0] for posts_api_endpoint_row in posts_api_endpoint_rows]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '3', 'message' : str(error)}

    # Fetching Author Names From "post_to_user_map" And "user_details" Tables:S4
    try:
        posts_api_endpoint_db_cursor.execute('''
            SELECT
                m.post_id,
                u.user_name
            FROM post_to_user_map AS m
            JOIN user_details AS u ON u.user_id = m.user_id
            WHERE m.post_id IN ({placeholders})
        '''.format(placeholders = ','.join('?' * len(posts_api_endpoint_post_id_list))), posts_api_endpoint_post_id_list)
        posts_api_endpoint_author_rows = posts_api_endpoint_db_cursor.fetchall()
        posts_api_endpoint_author_dict = {posts_api_endpoint_author_row[0] : posts_api_endpoint_author_row[1] for posts_api_endpoint_author_row in posts_api_endpoint_author_rows}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '4', 'message' : str(error)}

    # Fetching Like And Dislike User Names From "post_like_map" And "user_details" Tables:S5
    try:
        posts_api_endpoint_db_cursor.execute('''
            SELECT
                l.post_id,
                l.like_status,
                u.user_name
            FROM post_like_map AS l
            JOIN user_details AS u ON u.user_id = l.user_id
            WHERE l.post_id IN ({placeholders})
        '''.format(placeholders = ','.join('?' * len(posts_api_endpoint_post_id_list))), posts_api_endpoint_post_id_list)
        posts_api_endpoint_reaction_rows = posts_api_endpoint_db_cursor.fetchall()
        posts_api_endpoint_reaction_dict = {posts_api_endpoint_post_id : {'liked_users_list' : [], 'disliked_users_list' : []} for posts_api_endpoint_post_id in posts_api_endpoint_post_id_list}
        for posts_api_endpoint_reaction_row in posts_api_endpoint_reaction_rows:
            if posts_api_endpoint_reaction_row[1] == 'Like':
                posts_api_endpoint_reaction_dict[posts_api_endpoint_reaction_row[0]]['liked_users_list'].append(posts_api_endpoint_reaction_row[2])
            elif posts_api_endpoint_reaction_row[1] == 'DisLiKe':
                posts_api_endpoint_reaction_dict[posts_api_endpoint_reaction_row[0]]['disliked_users_list'].append(posts_api_endpoint_reaction_row[2])
        posts_api_endpoint_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '5', 'message' : str(error)}

    # Creating Posts Details JSON:S6
    try:
        posts_details_json = json.dumps([
            {
                'author_name' : posts_api_endpoint_author_dict.get(posts_api_endpoint_row[0], 'Unknown'),
                'post_title' : posts_api_endpoint_row[1],
                'post_body' : posts_api_endpoint_row[2],
                'like_count' : len(posts_api_endpoint_reaction_dict.get(posts_api_endpoint_row[0], {}).get('liked_users_list', [])),
                'dislike_count' : len(posts_api_endpoint_reaction_dict.get(posts_api_endpoint_row[0], {}).get('disliked_users_list', [])),
                'liked_users_list' : posts_api_endpoint_reaction_dict.get(posts_api_endpoint_row[0], {}).get('liked_users_list', []),
                'disliked_users_list' : posts_api_endpoint_reaction_dict.get(posts_api_endpoint_row[0], {}).get('disliked_users_list', [])
            }
            for posts_api_endpoint_row in posts_api_endpoint_rows
        ])
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '6', 'message' : str(error)}

    # Return Success:S7
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Posts-API-Endpoint',
            'step' : '7',
            'message' : posts_details_json
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '7', 'message' : str(error)}

# Define "reactions_api_endpoint" Function
def reactions_api_endpoint(database_file_path: str, post_id: str, reaction_status: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import json
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object & Checking Database File Existence:S2
    try:
        database_file_path_object = Path(database_file_path)
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Reactions-API-Endpoint', 'step' : '2', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '2', 'message' : str(error)}

    # Validating Reaction Status:S3
    try:
        if reaction_status not in ('Like', 'DisLiKe'):
            return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '3', 'message' : 'Invalid Reaction Status. Allowed Values Are "Like" Or "DisLiKe"'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '3', 'message' : str(error)}

    # Fetching Reacting User Names:S4
    try:
        reactions_api_endpoint_db_connection = sqlite3.connect(database_file_path_object)
        reactions_api_endpoint_db_cursor = reactions_api_endpoint_db_connection.cursor()
        reactions_api_endpoint_db_cursor.execute('''
            SELECT u.user_name
            FROM post_like_map AS l
            JOIN user_details AS u ON u.user_id = l.user_id
            WHERE l.post_id = ? AND l.like_status = ?
        ''', (post_id, reaction_status))
        reactions_api_endpoint_rows = reactions_api_endpoint_db_cursor.fetchall()
        reactions_api_endpoint_db_connection.close()

        reactions_user_list = [reactions_api_endpoint_row[0] for reactions_api_endpoint_row in reactions_api_endpoint_rows]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '4', 'message' : str(error)}

    # Return Success:S5
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Reactions-API-Endpoint',
            'step' : '5',
            'message' : json.dumps(reactions_user_list)
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Reactions-API-Endpoint', 'step' : '5', 'message' : str(error)}

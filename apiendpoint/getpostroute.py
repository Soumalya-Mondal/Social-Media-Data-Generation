# Define "get_post_route_function" Function
def get_post_route_function(database_file_path: str, records_limit: int) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Post-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Post-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching Post Details:S3
    try:
        get_post_route_function_db_connection = sqlite3.connect(database_file_path_object)
        get_post_route_function_db_cursor = get_post_route_function_db_connection.cursor()
        post_detail_rows = get_post_route_function_db_cursor.execute('''
            SELECT
                pr.user_first_name,
                pr.user_last_name,
                p.post_title,
                p.post_body
            FROM posts AS p
            JOIN profiles AS pr ON pr.user_id = p.user_id
            LIMIT ?
        ''', (records_limit,)).fetchall()
        get_post_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Post-Route-Function', 'step' : '3', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S4
    try:
        get_post_route_function_response_data = [
            {
                'author' : f"{(post_detail_row[0] or 'Unknown').title()} {(post_detail_row[1] or 'Unknown').title()}",
                'post_title' : str(post_detail_row[2] or 'Unknown'),
                'post_body' : str(post_detail_row[3] or 'Unknown')
            }
            for post_detail_row in post_detail_rows
        ]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Post-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Get-Post-Route-Function', 'step' : '5', 'message' : get_post_route_function_response_data}

# Define "users_api_endpoint" Function
def users_api_endpoint(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import json
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-API-Endpoint', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object & Checking Database File Existence:S2
    try:
        database_file_path_object = Path(database_file_path)
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Users-API-Endpoint', 'step' : '2', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-API-Endpoint', 'step' : '2', 'message' : str(error)}

    # Fetching User Details From "user_details" Table:S3
    try:
        users_api_endpoint_db_connection = sqlite3.connect(database_file_path_object)
        users_api_endpoint_db_cursor = users_api_endpoint_db_connection.cursor()
        users_api_endpoint_db_cursor.execute('''
            SELECT user_name, user_age, user_email, user_address, user_city, user_country
            FROM user_details
            ORDER BY RANDOM()
            LIMIT 100
        ''')
        user_details_json = json.dumps([dict(zip(['user_name', 'user_age', 'user_email', 'user_address', 'user_city', 'user_country'], user_details_row)) for user_details_row in users_api_endpoint_db_cursor.fetchall()])
        users_api_endpoint_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-API-Endpoint', 'step' : '3', 'message' : str(error)}

    # Return Success:S4
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Users-API-Endpoint',
            'step' : '4',
            'message' : user_details_json
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-API-Endpoint', 'step' : '4', 'message' : str(error)}

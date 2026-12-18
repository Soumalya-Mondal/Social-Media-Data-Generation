# Define "get_profile_route_function" Function
def get_profile_route_function(database_file_path: str, user_id: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        from datetime import datetime
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Profile-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Profile-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching User Profile Details:S3
    try:
        get_profile_route_function_db_connection = sqlite3.connect(database_file_path_object)
        get_profile_route_function_db_cursor = get_profile_route_function_db_connection.cursor()
        user_detail_row = get_profile_route_function_db_cursor.execute('''
            SELECT
                u.user_email,
                p.user_first_name,
                p.user_last_name,
                p.user_name,
                p.user_birth_day,
                p.user_birth_month,
                p.user_birth_year,
                p.user_address,
                p.user_city,
                p.user_country,
                p.user_bio
            FROM users AS u
            JOIN profiles AS p ON p.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchone()
        get_profile_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Profile-Route-Function', 'step' : '3', 'message' : str(error)}

    # Building Response Data:S4
    try:
        if user_detail_row is None:
            get_profile_route_function_response_data = {
                'user_email' : 'default@default.com',
                'user_first_name' : 'Unknown',
                'user_last_name' : 'Unknown',
                'user_name' : 'Unknown',
                'user_birth_date' : 'Unknown',
                'user_address' : 'Unknown',
                'user_city' : 'Unknown',
                'user_country' : 'Unknown',
                'user_bio' : 'Unknown'
            }
        else:
            get_profile_route_function_response_data = {
                'user_email' : str(user_detail_row[0] or 'default@default.com'),
                'user_first_name' : str(user_detail_row[1] or 'Unknown'),
                'user_last_name' : str(user_detail_row[2] or 'Unknown'),
                'user_name' : str(user_detail_row[3] or 'Unknown'),
                'user_birth_date' : datetime(int(user_detail_row[6]), int(user_detail_row[5]), int(user_detail_row[4])).strftime('%d-%b-%Y'),
                'user_address' : str(user_detail_row[7] or 'Unknown'),
                'user_city' : str(user_detail_row[8] or 'Unknown'),
                'user_country' : str(user_detail_row[9] or 'Unknown'),
                'user_bio' : str(user_detail_row[10] or 'Unknown')
            }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Profile-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Get-Profile-Route-Function', 'step' : '5', 'message' : get_profile_route_function_response_data}

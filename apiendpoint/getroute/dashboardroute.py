# Define "dashboard_route_function" Function
def dashboard_route_function(dummy_database_file_path: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching User Details:S3
    try:
        dashboard_route_function_db_connection = sqlite3.connect(dummy_database_file_path_object)
        dashboard_route_function_db_cursor = dashboard_route_function_db_connection.cursor()
        user_detail_rows = dashboard_route_function_db_cursor.execute('''
            SELECT
                u.user_email,
                u.user_is_verified,
                u.user_account_status,
                p.user_first_name,
                p.user_last_name,
                p.user_name,
                p.user_birth_day,
                p.user_birth_month,
                p.user_birth_year,
                p.user_birth_date,
                p.user_address,
                p.user_city,
                p.user_country,
                p.user_country_code,
                p.user_bio
            FROM users AS u
            JOIN profiles AS p ON p.user_id = u.user_id
        ''').fetchall()
        dashboard_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '3', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S4
    try:
        # Building Dashboard Route Response
        dashboard_route_function_response_data = [
            {
                'user_email' : str(user_detail_row[0] or 'default@default.com'),
                'user_is_verified' : str(user_detail_row[1] or 'false'),
                'user_account_status' : str(user_detail_row[2] or 'active'),
                'user_first_name' : str(user_detail_row[3] or 'Unknown'),
                'user_last_name' : str(user_detail_row[4] or 'Unknown'),
                'user_name' : str(user_detail_row[5] or 'Unknown'),
                'user_birth_day' : int(user_detail_row[6] or 1),
                'user_birth_month' : int(user_detail_row[7] or 1),
                'user_birth_year' : int(user_detail_row[8] or 1900),
                'user_birth_date' : str(user_detail_row[9] or '01-Jan-1900'),
                'user_address' : str(user_detail_row[10] or 'Unknown'),
                'user_city' : str(user_detail_row[11] or 'Unknown'),
                'user_country' : str(user_detail_row[12] or 'Unknown'),
                'user_country_code' : str(user_detail_row[13] or 'Unknown'),
                'user_bio' : str(user_detail_row[14] or 'Unknown')
            }
            for user_detail_row in user_detail_rows
        ]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Dashboard-Route-Function', 'step' : '5', 'message' : dashboard_route_function_response_data}

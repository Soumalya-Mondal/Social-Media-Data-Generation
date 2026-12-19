# Define "full_profile_route_function" Function
def full_profile_route_function(database_file_path: str, user_id: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Profile-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Profile-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching User Full Profile Details:S3
    try:
        full_profile_route_function_db_connection = sqlite3.connect(database_file_path_object)
        full_profile_route_function_db_cursor = full_profile_route_function_db_connection.cursor()
        full_profile_rows = full_profile_route_function_db_cursor.execute('''
            SELECT
                u.user_email,
                u.user_is_verified,
                u.user_account_status,
                p.user_first_name,
                p.user_last_name,
                p.user_name,
                p.user_birth_date,
                p.user_address,
                p.user_country,
                p.user_country_code,
                p.user_city,
                p.user_city_code,
                p.user_bio
            FROM users AS u
            JOIN profiles AS p ON p.user_id = u.user_id
            WHERE u.user_id = ?
        ''', (user_id,)).fetchall()
        full_profile_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Profile-Route-Function', 'step' : '3', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S4
    try:
        # Building Full Profile Route Response
        if full_profile_rows:
            full_profile_route_function_response_data = {
                'user_profile_details' : {
                    'user_email' : str(full_profile_rows[0][0] or 'default@default.com'),
                    'user_is_verified' : str(full_profile_rows[0][1] or 'false'),
                    'user_account_status' : str(full_profile_rows[0][2] or 'active'),
                    'user_first_name' : str(full_profile_rows[0][3] or 'Unknown'),
                    'user_last_name' : str(full_profile_rows[0][4] or 'Unknown'),
                    'user_name' : str(full_profile_rows[0][5] or 'Unknown'),
                    'user_birth_date' : str(full_profile_rows[0][6] or '01-Jan-1900'),
                    'user_address' : str(full_profile_rows[0][7] or 'Unknown'),
                    'user_country' : str(full_profile_rows[0][8] or 'Unknown'),
                    'user_country_code' : str(full_profile_rows[0][9] or 'Unknown'),
                    'user_city' : str(full_profile_rows[0][10] or 'Unknown'),
                    'user_city_code' : str(full_profile_rows[0][11] or 'Unknown'),
                    'user_bio' : str(full_profile_rows[0][12] or 'Unknown')
                }
            }
        else:
            full_profile_route_function_response_data = {
                'user_profile_details' : {
                    'user_email' : 'default@default.com',
                    'user_is_verified' : 'false',
                    'user_account_status' : 'active',
                    'user_first_name' : 'Unknown',
                    'user_last_name' : 'Unknown',
                    'user_name' : 'Unknown',
                    'user_birth_date' : '01-Jan-1900',
                    'user_address' : 'Unknown',
                    'user_country' : 'Unknown',
                    'user_country_code' : 'Unknown',
                    'user_city' : 'Unknown',
                    'user_city_code' : 'Unknown',
                    'user_bio' : 'Unknown'
                }
            }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Profile-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Full-Profile-Route-Function', 'step' : '5', 'message' : full_profile_route_function_response_data}

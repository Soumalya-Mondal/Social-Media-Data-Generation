# Define "get_users_route_function" Function
def get_users_route_function(dummy_database_file_path: str, records_limit: int, requested_fields: list | None = None) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        from datetime import datetime
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '2', 'message' : str(error)}

    # Validating Requested Fields:S3
    try:
        available_fields = {
            'user_first_name',
            'user_last_name',
            'user_email',
            'user_name',
            'user_birth_date',
            'user_address',
            'user_city',
            'user_country',
            'user_bio'
        }
        if requested_fields is None:
            validated_fields = list(available_fields)
        else:
            validated_fields = list(dict.fromkeys(requested_fields))
            invalid_fields = [field for field in validated_fields if field not in available_fields]
            if invalid_fields:
                return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '3', 'message' : f'Invalid field(s): {invalid_fields}'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching User Details:S4
    try:
        get_users_route_function_db_connection = sqlite3.connect(dummy_database_file_path_object)
        get_users_route_function_db_cursor = get_users_route_function_db_connection.cursor()
        user_detail_rows = get_users_route_function_db_cursor.execute('''
            SELECT
                p.user_first_name,
                p.user_last_name,
                u.user_email,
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
            LIMIT ?
        ''', (records_limit,)).fetchall()
        get_users_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '4', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S5
    try:
        full_user_detail_rows = [
            {
                'user_first_name' : str(user_detail_row[0]),
                'user_last_name' : str(user_detail_row[1]),
                'user_email' : str(user_detail_row[2]),
                'user_name' : str(user_detail_row[3]),
                'user_birth_date' : datetime(int(user_detail_row[6]), int(user_detail_row[5]), int(user_detail_row[4])).strftime('%d-%b-%Y'),
                'user_address' : str(user_detail_row[7]),
                'user_city' : str(user_detail_row[8]),
                'user_country' : str(user_detail_row[9]),
                'user_bio' : str(user_detail_row[10])
            }
            for user_detail_row in user_detail_rows
        ]
        get_users_route_function_response_data = [
            {field : full_user_detail[field] for field in validated_fields}
            for full_user_detail in full_user_detail_rows
        ]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '5', 'message' : str(error)}

    # Returning JSON Response:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Get-Users-Route-Function', 'step' : '6', 'message' : get_users_route_function_response_data}

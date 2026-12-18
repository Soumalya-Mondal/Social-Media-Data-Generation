# Define "get_users_route_function" Function
def get_users_route_function(dummy_database_file_path: str, records_limit: int, requested_fields: list | None = None) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '2', 'message' : str(error)}

    # Validating Requested Fields:S3
    try:
        available_fields = [
            'user_id',
            'user_email',
            'user_is_verified',
            'user_account_status',
            'user_first_name',
            'user_last_name',
            'user_name',
            'user_birth_day',
            'user_birth_month',
            'user_birth_year',
            'user_birth_date',
            'user_address',
            'user_city',
            'user_country',
            'user_country_code',
            'user_bio'
        ]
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
        get_users_route_function_db_connection.row_factory = sqlite3.Row
        get_users_route_function_db_cursor = get_users_route_function_db_connection.cursor()
        user_detail_rows = get_users_route_function_db_cursor.execute('''
            SELECT
                u.user_id,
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
            LIMIT ?
        ''', (records_limit,)).fetchall()
        get_users_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '4', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S5
    try:
        default_values = {
            'user_id' : 'Unknown',
            'user_email' : 'default@default.com',
            'user_password_hash' : 'Unknown',
            'user_is_verified' : 'false',
            'user_account_status' : 'active',
            'user_first_name' : 'Unknown',
            'user_last_name' : 'Unknown',
            'user_name' : 'Unknown',
            'user_birth_day' : 1,
            'user_birth_month' : 1,
            'user_birth_year' : 1900,
            'user_birth_date' : '01-Jan-1900',
            'user_address' : 'Unknown',
            'user_city' : 'Unknown',
            'user_country' : 'Unknown',
            'user_country_code' : 'Unknown',
            'user_bio' : 'Unknown',
            'row_created_at' : 'Unknown'
        }
        full_user_detail_rows = []
        for user_detail_row in user_detail_rows:
            row_dict = dict(user_detail_row)
            full_user_detail = {}
            for field in available_fields:
                value = row_dict.get(field)
                if value is None or value == '':
                    value = default_values[field]
                full_user_detail[field] = str(value)
            full_user_detail_rows.append(full_user_detail)
        get_users_route_function_response_data = [
            {field : full_user_detail[field] for field in validated_fields}
            for full_user_detail in full_user_detail_rows
        ]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Users-Route-Function', 'step' : '5', 'message' : str(error)}

    # Returning JSON Response:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Get-Users-Route-Function', 'step' : '6', 'message' : get_users_route_function_response_data}

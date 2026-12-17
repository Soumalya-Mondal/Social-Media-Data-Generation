# Define "users_route_function" Function
from typing import Union

def users_route_function(database_file_path: str) -> dict[str, Union[str, int, list[dict[str, str]]]]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching User Details:S3
    try:
        users_route_function_db_connection = sqlite3.connect(database_file_path_object)
        users_route_function_db_cursor = users_route_function_db_connection.cursor()
        user_detail_rows = users_route_function_db_cursor.execute('''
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
        ''').fetchall()

        users_route_function_response_data = [
            {
                'user_first_name' : str(user_detail_row[0]),
                'user_last_name' : str(user_detail_row[1]),
                'user_email' : str(user_detail_row[2]),
                'user_name' : str(user_detail_row[3]),
                'user_birth_day' : str(user_detail_row[4]),
                'user_birth_month' : str(user_detail_row[5]),
                'user_birth_year' : str(user_detail_row[6]),
                'user_address' : str(user_detail_row[7]),
                'user_city' : str(user_detail_row[8]),
                'user_country' : str(user_detail_row[9]),
                'user_bio' : str(user_detail_row[10])
            }
            for user_detail_row in user_detail_rows
        ]
        users_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Route-Function', 'step' : '3', 'message' : str(error)}

    # Returning JSON Response:S4
    return {'status' : 'SUCCESS', 'file_name' : 'Users-Route-Function', 'step' : '4', 'message' : users_route_function_response_data}

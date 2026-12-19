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

    # Connecting To Database And Fetching Total Users Count:S3
    try:
        total_users_db_connection = sqlite3.connect(dummy_database_file_path_object)
        total_users_db_cursor = total_users_db_connection.cursor()
        total_users_count = total_users_db_cursor.execute('''
            SELECT COUNT(*) AS total_users_count
            FROM users
        ''').fetchone()[0]
        total_users_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching Total Posts Count:S4
    try:
        total_posts_db_connection = sqlite3.connect(dummy_database_file_path_object)
        total_posts_db_cursor = total_posts_db_connection.cursor()
        total_posts_count = total_posts_db_cursor.execute('''
            SELECT COUNT(*) AS total_posts_count
            FROM posts
        ''').fetchone()[0]
        total_posts_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '4', 'message' : str(error)}

    # Connecting To Database And Fetching Users Count Grouped By Country Code:S5
    try:
        users_count_db_connection = sqlite3.connect(dummy_database_file_path_object)
        users_count_db_cursor = users_count_db_connection.cursor()
        users_count_rows = users_count_db_cursor.execute('''
            SELECT
                user_country_code,
                user_country,
                COUNT(*) AS users_count
            FROM profiles
            GROUP BY user_country_code
            ORDER BY user_country_code ASC
        ''').fetchall()
        users_count_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '5', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S6
    try:
        # Building Dashboard Route Response
        dashboard_route_function_response_data = {
            'users_count' : int(total_users_count or 0),
            'posts_count' : int(total_posts_count or 0),
            'country_users' : [
                {
                    'country_code' : str(users_count_row[0] or 'Unknown'),
                    'country' : str(users_count_row[1] or 'Unknown'),
                    'users_count' : int(users_count_row[2] or 0)
                }
                for users_count_row in users_count_rows
            ]
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '6', 'message' : str(error)}

    # Returning JSON Response:S7
    return {'status' : 'SUCCESS', 'file_name' : 'Dashboard-Route-Function', 'step' : '7', 'message' : dashboard_route_function_response_data}

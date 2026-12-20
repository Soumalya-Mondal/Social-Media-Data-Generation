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

    # Connecting To Database And Fetching Total Users Count And Total Posts Count:S3
    try:
        total_counts_db_connection = sqlite3.connect(dummy_database_file_path_object)
        total_counts_db_cursor = total_counts_db_connection.cursor()
        total_counts_row = total_counts_db_cursor.execute('''
            SELECT
                (SELECT COUNT(*) FROM users) AS total_users_count,
                (SELECT COUNT(*) FROM posts) AS total_posts_count
        ''').fetchone()
        total_counts_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '3', 'message' : str(error)}

    # Connecting To Database And Fetching Users Count Grouped By "user_country_code" And "user_city_code":S4
    try:
        users_count_db_connection = sqlite3.connect(dummy_database_file_path_object)
        users_count_db_cursor = users_count_db_connection.cursor()
        users_count_rows = users_count_db_cursor.execute('''
            SELECT
                user_country_code,
                user_country,
                user_city_code,
                user_city,
                user_first_name,
                user_last_name,
                COUNT(*) AS users_count
            FROM profiles
            GROUP BY user_country_code, user_city_code, user_first_name, user_last_name
            ORDER BY user_country_code ASC, user_city_code ASC
        ''').fetchall()
        users_count_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '4', 'message' : str(error)}

    # Reconstructing Database Result And Building Response Data:S5
    try:
        # Building Country-City Wise Users Data Structure
        city_users_data = {}
        for users_count_row in users_count_rows:
            city_key = (str(users_count_row[0] or 'Unknown'), str(users_count_row[2] or 'Unknown'))
            if city_key not in city_users_data:
                city_users_data[city_key] = {
                    'country_code' : str(users_count_row[0] or 'Unknown'),
                    'country' : str(users_count_row[1] or 'Unknown'),
                    'city_code' : str(users_count_row[2] or 'Unknown'),
                    'city' : str(users_count_row[3] or 'Unknown'),
                    'user_counts' : 0,
                    'user_names' : []
                }

            city_users_data[city_key]['user_counts'] += int(users_count_row[6] or 0)
            city_users_data[city_key]['user_names'].extend([
                f"{(str(users_count_row[4] or 'Unknown')).title()} {(str(users_count_row[5] or 'Unknown')).title()}"
            ] * int(users_count_row[6] or 0))

        # Grouping City Entries Under Country
        country_users_data = {}
        for city_key, city_data in city_users_data.items():
            if city_data['country_code'] not in country_users_data:
                country_users_data[city_data['country_code']] = {
                    'country_code' : city_data['country_code'],
                    'country' : city_data['country'],
                    'user_counts' : 0,
                    'city_users' : []
                }
            country_users_data[city_data['country_code']]['user_counts'] += city_data['user_counts']
            country_users_data[city_data['country_code']]['city_users'].append({
                'city_code' : city_data['city_code'],
                'city' : city_data['city'],
                'user_counts' : city_data['user_counts'],
                'user_names' : city_data['user_names']
            })

        # Building Dashboard Route Response
        dashboard_route_function_response_data = {
            'user_counts' : int(total_counts_row[0] or 0),
            'post_counts' : int(total_counts_row[1] or 0),
            'country_users' : list(country_users_data.values())
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dashboard-Route-Function', 'step' : '5', 'message' : str(error)}

    # Returning JSON Response:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Dashboard-Route-Function', 'step' : '6', 'message' : dashboard_route_function_response_data}

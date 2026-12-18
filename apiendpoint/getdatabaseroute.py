# Define "get_database_route_function" Function
def get_database_route_function(dummy_database_file_path: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Database-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Database-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching Table Row Counts:S3
    try:
        tables = ('users', 'profiles', 'follows', 'posts', 'likes', 'comments')
        get_database_route_function_db_connection = sqlite3.connect(dummy_database_file_path_object)
        table_counts = {}
        for table in tables:
            count = get_database_route_function_db_connection.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            table_counts[table] = int(count or 0)
        get_database_route_function_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Get-Database-Route-Function', 'step' : '3', 'message' : str(error)}

    # Returning JSON Response:S4
    return {'status' : 'SUCCESS', 'file_name' : 'Get-Database-Route-Function', 'step' : '4', 'message' : table_counts}

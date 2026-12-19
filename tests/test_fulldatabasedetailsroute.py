# Define Test "test_full_database_details_route_function_empty_database"
def test_full_database_details_route_function_empty_database() -> None:
    # Importing Python Modules
    import tempfile
    import sqlite3
    from pathlib import Path

    # Creating Empty Database File
    with tempfile.NamedTemporaryFile(suffix = '.db', delete = False) as temp_database_file:
        temp_database_file_path = temp_database_file.name

    try:
        # Initializing Empty Schema
        empty_db_connection = sqlite3.connect(temp_database_file_path)
        empty_db_connection.execute('CREATE TABLE users (user_id TEXT PRIMARY KEY)')
        empty_db_connection.commit()
        empty_db_connection.close()

        # Importing User-Defined Function
        import sys
        sys.path.append(str(Path.cwd()))
        from apiendpoint.fulldatabasedetailsroute import full_database_details_route_function

        # Calling "full_database_details_route_function" Function
        full_database_details_route_function_response = full_database_details_route_function(database_file_path = temp_database_file_path)
        assert full_database_details_route_function_response['status'] == 'SUCCESS', f"Expected SUCCESS, got {full_database_details_route_function_response['status']}"
        assert 'message' in full_database_details_route_function_response
        assert 'records' in full_database_details_route_function_response['message']
        assert 'user_details' in full_database_details_route_function_response['message']['records']
        assert full_database_details_route_function_response['message']['records']['user_details'] == []
    finally:
        # Removing Temporary Database File
        Path(temp_database_file_path).unlink(missing_ok = True)


# Running Test Directly
if __name__ == '__main__':
    test_full_database_details_route_function_empty_database()
    print('PASS - test_full_database_details_route_function_empty_database')

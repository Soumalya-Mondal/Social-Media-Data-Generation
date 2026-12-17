if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
        from flask import Flask, jsonify, request
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')
        sys.exit(1)

    # Appending System Path & Importing User-Defined Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from createrecords.createdummyrecords import create_dummy_records
        from apiendpoint.databaseroute import database_route_function
        from apiendpoint.homeroute import home_route_function
        from apiendpoint.usersroute import users_route_function
    except Exception as error:
        print(f'ERROR - [App:S2] - {str(error)}')
        sys.exit(1)

    # Creating Parent Folder Path Object And ".env" File Path Object:S3
    try:
        parent_folder_path = Path.cwd()
        parent_folder_path_object = Path(parent_folder_path)
        env_file_path_object = Path(parent_folder_path) / '.env'
        database_folder_path = Path(parent_folder_path) / 'database'
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [App:S3] - {str(error)}')
        sys.exit(1)

    # Creating Flask Application Object:S4
    try:
        flask_app = Flask(__name__)
    except Exception as error:
        print(f'ERROR - [App:S4] - {str(error)}')
        sys.exit(1)

    # Creating Dummy Records Before Starting Flask Application:S5
    try:
        create_dummy_records_response = create_dummy_records(
            database_file_path = str(database_file_path),
            env_file_path = str(env_file_path_object)
        )
        if create_dummy_records_response['status'] == 'ERROR':
            print(f"ERROR - [{create_dummy_records_response['file_name']}:{create_dummy_records_response['step']}] - {create_dummy_records_response['message']}")
            sys.exit(1)
        elif create_dummy_records_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {create_dummy_records_response['message']}")
    except Exception as error:
        print(f'ERROR - [App:S5] - {str(error)}')
        sys.exit(1)

    # Define Home "/" Route:S6
    @flask_app.route('/', methods = ['GET'])
    def home():
        try:
            home_route_function_response = home_route_function()
            if home_route_function_response['status'] == 'SUCCESS':
                return jsonify({'message' : home_route_function_response['message']}), 200
            elif home_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{home_route_function_response['file_name']}:{home_route_function_response['step']}] - {home_route_function_response['message']}")
                return jsonify({'message' : home_route_function_response['message']}), 500
            else:
                return jsonify({'message' : 'Unknown Status'}), 500
        except Exception as error:
            print(f'ERROR - [App:S6] - {str(error)}')
            return jsonify({'message' : str(error)}), 500

    # Define Database "/database" Route:S7
    @flask_app.route('/database', methods = ['GET'])
    def database():
        try:
            database_route_function_response = database_route_function(database_file_path = str(database_file_path))
            if database_route_function_response['status'] == 'SUCCESS':
                return jsonify({'records' : database_route_function_response['message']}), 200
            elif database_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{database_route_function_response['file_name']}:{database_route_function_response['step']}] - {database_route_function_response['message']}")
                return jsonify({'message' : database_route_function_response['message']}), 500
            else:
                return jsonify({'message' : 'Unknown Status'}), 500
        except Exception as error:
            print(f'ERROR - [App:S7] - {str(error)}')
            return jsonify({'message' : str(error)}), 500

    # Define Users "/api/users" Route:S8
    @flask_app.route('/api/users', methods = ['GET'])
    def users():
        try:
            records_query_value = request.args.get('records', '10')
            try:
                records_limit = int(records_query_value)
            except ValueError:
                return jsonify({'message' : 'Invalid "records" Parameter; It Must Be An Integer.'}), 400
            users_route_function_response = users_route_function(database_file_path = str(database_file_path), records_limit = records_limit)
            if users_route_function_response['status'] == 'SUCCESS':
                return jsonify({'records' : users_route_function_response['message']}), 200
            elif users_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{users_route_function_response['file_name']}:{users_route_function_response['step']}] - {users_route_function_response['message']}")
                return jsonify({'message' : users_route_function_response['message']}), 500
            else:
                return jsonify({'message' : 'Unknown Status'}), 500
        except Exception as error:
            print(f'ERROR - [App:S8] - {str(error)}')
            return jsonify({'message' : str(error)}), 500

    # Starting Flask Application:S9
    try:
        flask_app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = False)
    except Exception as error:
        print(f'ERROR - [App:S9] - {str(error)}')
        sys.exit(1)

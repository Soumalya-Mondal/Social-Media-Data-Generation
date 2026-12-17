if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
        from flask import Flask, jsonify, request
        from datetime import datetime
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')
        sys.exit(1)

    # Appending System Path & Importing User-Defined Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from createrecords.createdummyrecords import create_dummy_records
        from apiendpoint.getdatabaseroute import get_database_route_function
        from apiendpoint.gethomeroute import get_home_route_function
        from apiendpoint.getusersroute import get_users_route_function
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
        log_folder_path = Path(parent_folder_path) / 'log'
        log_file_path = Path(log_folder_path) / 'ServerLog.log'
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

    # Defining "write_server_log" Helper Function:S6
    try:
        def write_server_log(log_file_path: str, request_method: str, request_path: str, response_status_code: int, client_ip: str) -> dict[str, str] | None:
            current_timestamp = datetime.now().strftime('%d-%b-%Y %I:%M:%S%p')
            log_entry = f'[{current_timestamp}] method=\"{request_method}\" path=\"{request_path}\" status_code=\"{response_status_code}\" client_ip=\"{client_ip}\"\n'
            with open(log_file_path, 'a', encoding = 'utf-8') as log_file:
                log_file.write(log_entry)
    except Exception as error:
        print(f'ERROR - [App:S6] - {str(error)}')
        sys.exit(1)

    # Define Home "/" Route:S7
    @flask_app.route('/', methods = ['GET'])
    def home():
        try:
            # Calling "get_home_route_function" Function
            get_home_route_function_response = get_home_route_function()
            if get_home_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'message' : get_home_route_function_response['message'], 'system_info' : get_home_route_function_response['system_info']}), 200)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            elif get_home_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{get_home_route_function_response['file_name']}:{get_home_route_function_response['step']}] - {get_home_route_function_response['message']}")
                response = (jsonify({'message' : get_home_route_function_response['message']}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S6] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
            return response

    # Define Database "/database" Route:S8
    @flask_app.route('/database', methods = ['GET'])
    def database():
        try:
            # Calling "get_database_route_function" Function
            get_database_route_function_response = get_database_route_function(database_file_path = str(database_file_path))
            if get_database_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : get_database_route_function_response['message']}), 200)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            elif get_database_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{get_database_route_function_response['file_name']}:{get_database_route_function_response['step']}] - {get_database_route_function_response['message']}")
                response = (jsonify({'message' : get_database_route_function_response['message']}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S7] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
            return response

    # Define Users "/api/users" Route:S9
    @flask_app.route('/api/users', methods = ['GET'])
    def users():
        try:
            # Fetching "records" URL Parameter
            try:
                records_limit = int(request.args.get('records', '10'))
            except ValueError:
                response = (jsonify({'message' : 'Invalid "records" Parameter; It Must Be An Integer.'}), 400)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response

            # Fetching "fields" URL Parameter
            try:
                fields_query_value = request.args.get('fields')
                requested_fields = [field.strip() for field in fields_query_value.split(',') if field.strip()] if fields_query_value else None
            except Exception:
                response = (jsonify({'message' : 'Invalid "fields" Parameter; It Must Be A Comma-Separated String.'}), 400)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response

            # Calling "get_users_route_function" Function
            get_users_route_function_response = get_users_route_function(database_file_path = str(database_file_path), records_limit = records_limit, requested_fields = requested_fields)
            if get_users_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : get_users_route_function_response['message']}), 200)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            elif get_users_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{get_users_route_function_response['file_name']}:{get_users_route_function_response['step']}] - {get_users_route_function_response['message']}")
                response = (jsonify({'message' : get_users_route_function_response['message']}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S8] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_file_path = str(log_file_path), request_method = request.method, request_path = request.path, response_status_code = response[1], client_ip = request.remote_addr or 'unknown')
            return response

    # Starting Flask Application:S10
    try:
        flask_app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = False)
    except Exception as error:
        print(f'ERROR - [App:S10] - {str(error)}')
        sys.exit(1)
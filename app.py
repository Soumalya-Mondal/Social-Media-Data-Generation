if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import json
        import sys
        from pathlib import Path
        from urllib.parse import urlencode
        from flask import Flask, jsonify, request
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')
        sys.exit(1)

    # Appending System Path & Importing User-Defined Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from apiendpoint.getroute.homeroute import home_route_function
        from apiendpoint.getroute.databaseroute import database_route_function
        from apiendpoint.getroute.usersroute import users_route_function
        from apiendpoint.getroute.postroute import post_route_function
        from apiendpoint.getroute.profileroute import profile_route_function
        from log.writeserverlog import write_server_log
    except Exception as error:
        print(f'ERROR - [App:S2] - {str(error)}')
        sys.exit(1)

    # Creating Parent Folder Path Object And Database File Path Object:S3
    try:
        parent_folder_path = Path.cwd()
        log_folder_path = Path(parent_folder_path) / 'log'
        log_database_file_path = Path(log_folder_path) / 'ServerLog.db'
        database_folder_path = Path(parent_folder_path) / 'database'
        dummy_database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [App:S3] - {str(error)}')
        sys.exit(1)

    # Creating Flask Application Object:S4
    try:
        flask_app = Flask(__name__)
    except Exception as error:
        print(f'ERROR - [App:S4] - {str(error)}')
        sys.exit(1)

    # Define Home "/" Route:S5
    @flask_app.route('/', methods = ['GET'])
    def home():
        try:
            # Calling "home_route_function" Function
            home_route_function_response = home_route_function()
            if home_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'message' : home_route_function_response['message'], 'system_info' : home_route_function_response['system_info']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif home_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{home_route_function_response['file_name']}:{home_route_function_response['step']}] - {home_route_function_response['message']}")
                response = (jsonify({'message' : home_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S5] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define Database "/database" Route:S6
    @flask_app.route('/database', methods = ['GET'])
    def database():
        try:
            # Calling "database_route_function" Function
            database_route_function_response = database_route_function(dummy_database_file_path = str(dummy_database_file_path))
            if database_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : database_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif database_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{database_route_function_response['file_name']}:{database_route_function_response['step']}] - {database_route_function_response['message']}")
                response = (jsonify({'message' : database_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S6] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define Users "/api/users" Route:S7
    @flask_app.route('/api/users', methods = ['GET'])
    def users():
        try:
            # Fetching "records" URL Parameter
            try:
                records_limit = int(request.args.get('records', '10'))
            except ValueError:
                response = (jsonify({'message' : 'Invalid "records" Parameter; It Must Be An Integer.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "users_route_function" Function
            users_route_function_response = users_route_function(dummy_database_file_path = str(dummy_database_file_path), records_limit = records_limit)
            if users_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : users_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif users_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{users_route_function_response['file_name']}:{users_route_function_response['step']}] - {users_route_function_response['message']}")
                response = (jsonify({'message' : users_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S7] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define Posts "/api/posts" Route:S8
    @flask_app.route('/api/posts', methods = ['GET'])
    def posts():
        try:
            # Fetching "records" URL Parameter
            try:
                records_limit = int(request.args.get('records', '10'))
            except ValueError:
                response = (jsonify({'message' : 'Invalid "records" Parameter; It Must Be An Integer.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "post_route_function" Function
            post_route_function_response = post_route_function(database_file_path = str(dummy_database_file_path), records_limit = records_limit)
            if post_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : post_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif post_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{post_route_function_response['file_name']}:{post_route_function_response['step']}] - {post_route_function_response['message']}")
                response = (jsonify({'message' : post_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S8] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define Profile "/api/profile" Route:S9
    @flask_app.route('/api/profile', methods = ['GET'])
    def profile():
        try:
            # Fetching "userid" URL Parameter
            user_id = request.args.get('userid')
            if not user_id:
                response = (jsonify({'message' : 'Missing userid Parameter; Provide A Valid User Identifier.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "profile_route_function" Function
            profile_route_function_response = profile_route_function(database_file_path = str(dummy_database_file_path), user_id = str(user_id))
            if profile_route_function_response['status'] == 'SUCCESS':
                response = (jsonify(profile_route_function_response['message']), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif profile_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{profile_route_function_response['file_name']}:{profile_route_function_response['step']}] - {profile_route_function_response['message']}")
                response = (jsonify({'message' : profile_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S9] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Starting Flask Application:S10
    try:
        flask_app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = False)
    except Exception as error:
        print(f'ERROR - [App:S10] - {str(error)}')
        sys.exit(1)

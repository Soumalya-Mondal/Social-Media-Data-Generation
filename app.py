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
        from apiendpoint.homeroute import home_route_function
        from apiendpoint.healthroute import health_route_function
        from apiendpoint.dashboardroute import dashboard_route_function
        from apiendpoint.profileroute import profile_route_function
        from apiendpoint.fulluserprofileroute import full_user_profile_route_function
        from apiendpoint.fulldatabasedetailsroute import full_database_details_route_function
        from apiendpoint.userpostsroute import user_posts_route_function
        from apiendpoint.postroute import post_route_function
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
                response = (jsonify({'message' : home_route_function_response['message']}), 200)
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

    # Define Health "/health" Route:S6
    @flask_app.route('/health', methods = ['GET'])
    def health():
        try:
            # Calling "health_route_function" Function
            health_route_function_response = health_route_function()
            if health_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'system_info' : health_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif health_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{health_route_function_response['file_name']}:{health_route_function_response['step']}] - {health_route_function_response['message']}")
                response = (jsonify({'message' : health_route_function_response['message']}), 500)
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

    # Define Dashboard "/dashboard" Route:S7
    @flask_app.route('/dashboard', methods = ['GET'])
    def dashboard():
        try:
            # Calling "dashboard_route_function" Function
            dashboard_route_function_response = dashboard_route_function(dummy_database_file_path = str(dummy_database_file_path))
            if dashboard_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : dashboard_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif dashboard_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{dashboard_route_function_response['file_name']}:{dashboard_route_function_response['step']}] - {dashboard_route_function_response['message']}")
                response = (jsonify({'message' : dashboard_route_function_response['message']}), 500)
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

    # Define Full Database Details "/api/fulldatabasedetails" Route:S8
    @flask_app.route('/api/fulldatabasedetails', methods = ['GET'])
    def full_database_details():
        try:
            # Calling "full_database_details_route_function" Function
            full_database_details_route_function_response = full_database_details_route_function(database_file_path = str(dummy_database_file_path))
            if full_database_details_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'records' : full_database_details_route_function_response['message']['records']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif full_database_details_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{full_database_details_route_function_response['file_name']}:{full_database_details_route_function_response['step']}] - {full_database_details_route_function_response['message']}")
                response = (jsonify({'message' : full_database_details_route_function_response['message']}), 500)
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
                response = (jsonify({'user_details' : profile_route_function_response['message']}), 200)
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

    # Define Full User Profile "/api/fulluserprofile" Route:S10
    @flask_app.route('/api/fulluserprofile', methods = ['GET'])
    def full_user_profile():
        try:
            # Fetching "userid" URL Parameter
            user_id = request.args.get('userid')
            if not user_id:
                response = (jsonify({'message' : 'Missing userid Parameter; Provide A Valid User Identifier.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "full_user_profile_route_function" Function
            full_user_profile_route_function_response = full_user_profile_route_function(database_file_path = str(dummy_database_file_path), user_id = str(user_id))
            if full_user_profile_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'user_details' : full_user_profile_route_function_response['message']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif full_user_profile_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{full_user_profile_route_function_response['file_name']}:{full_user_profile_route_function_response['step']}] - {full_user_profile_route_function_response['message']}")
                response = (jsonify({'message' : full_user_profile_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S10] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define User Posts "/api/userposts" Route:S11
    @flask_app.route('/api/userposts', methods = ['GET'])
    def user_posts():
        try:
            # Fetching "userid" URL Parameter
            user_id = request.args.get('userid')
            if not user_id:
                response = (jsonify({'message' : 'Missing userid Parameter; Provide A Valid User Identifier.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "user_posts_route_function" Function
            user_posts_route_function_response = user_posts_route_function(database_file_path = str(dummy_database_file_path), user_id = str(user_id))
            if user_posts_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'user_post_details' : user_posts_route_function_response['message']['records']}), 200)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            elif user_posts_route_function_response['status'] == 'ERROR':
                print(f"ERROR - [{user_posts_route_function_response['file_name']}:{user_posts_route_function_response['step']}] - {user_posts_route_function_response['message']}")
                response = (jsonify({'message' : user_posts_route_function_response['message']}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
            else:
                response = (jsonify({'message' : 'Unknown Status'}), 500)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response
        except Exception as error:
            print(f'ERROR - [App:S11] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Define Post "/api/post" Route:S12
    @flask_app.route('/api/post', methods = ['GET'])
    def post():
        try:
            # Fetching "postid" URL Parameter
            post_id = request.args.get('postid')
            if not post_id:
                response = (jsonify({'message' : 'Missing postid Parameter; Provide A Valid Post Identifier.'}), 400)
                write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
                return response

            # Calling "post_route_function" Function
            post_route_function_response = post_route_function(database_file_path = str(dummy_database_file_path), post_id = str(post_id))
            if post_route_function_response['status'] == 'SUCCESS':
                response = (jsonify({'post_details' : post_route_function_response['message']}), 200)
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
            print(f'ERROR - [App:S12] - {str(error)}')
            response = (jsonify({'message' : str(error)}), 500)
            write_server_log(log_database_file_path = str(log_database_file_path), request_method = str(request.method), request_http_headers = json.dumps(dict(request.headers)), request_path = str(request.path), request_parameter = str(urlencode(request.args)), response_status_code = int(response[1]), response_http_headers = json.dumps(dict(response[0].headers)), response_size_in_bytes = len(response[0].get_data()), client_ip = str(request.remote_addr) if request.remote_addr else 'unknown')
            return response

    # Starting Flask Application:S13
    try:
        flask_app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = False)
    except Exception as error:
        print(f'ERROR - [App:S13] - {str(error)}')
        sys.exit(1)

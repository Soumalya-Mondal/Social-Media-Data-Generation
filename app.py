if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
        from flask import Flask
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')

    # Appending System Path & Importing User-Defined Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from createrecords.createdummyrecords import create_dummy_records
    except Exception as error:
        print(f'ERROR - [App:S2] - {str(error)}')

    # Creating Parent Folder Path Object And ".env" File Path Object:S3
    try:
        parent_folder_path = Path.cwd()
        parent_folder_path_object = Path(parent_folder_path)
        env_file_path_object = Path(parent_folder_path) / '.env'
    except Exception as error:
        print(f'ERROR - [App:S3] - {str(error)}')

    # Creating Flask Application Object:S4
    try:
        flask_app = Flask(__name__)
    except Exception as error:
        print(f'ERROR - [App:S4] - {str(error)}')

    # Creating Dummy Records Before Starting Flask Application:S5
    try:
        create_dummy_records_response = create_dummy_records(
            parent_folder_path = str(parent_folder_path_object),
            env_file_path = str(env_file_path_object)
        )
        if create_dummy_records_response['status'] == 'ERROR':
            print(f"ERROR - [{create_dummy_records_response['file_name']}:{create_dummy_records_response['step']}] - {create_dummy_records_response['message']}")
        elif create_dummy_records_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {create_dummy_records_response['message']}")
    except Exception as error:
        print(f'ERROR - [App:S5] - {str(error)}')

    # Define Home Route:S6
    @flask_app.route('/')
    def home():
        # Returning Simple Response:S7
        try:
            return {'status' : 'SUCCESS', 'message' : 'Welcome To Social Media Data Generation API'}
        except Exception as error:
            return {'status' : 'ERROR', 'message' : str(error)}, 500

    # Starting Flask Application:S8
    try:
        flask_app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = False)
    except Exception as error:
        print(f'ERROR - [App:S8] - {str(error)}')

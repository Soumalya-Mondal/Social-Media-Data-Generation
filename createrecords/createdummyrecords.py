# Define "create_dummy_records" Function
def create_dummy_records(parent_folder_path: str, env_file_path: str) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        import sys
        import os
        from pathlib import Path
        from dotenv import load_dotenv
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '1', 'message' : str(error)}

    # Creating Parent Folder Path Object And Env File Path Object:S2
    try:
        parent_folder_path_object = Path(parent_folder_path)
        env_file_path_object = Path(env_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '2', 'message' : str(error)}

    # Appending System Path & Importing User-Define Function:S3
    try:
        sys.path.append(str(parent_folder_path_object))
        from createrecords.supportscripts.dbtablecreate import db_table_create
        from createrecords.supportscripts.usersgenerator import users_generator
        from createrecords.supportscripts.followersgeneration import followers_generation
        from createrecords.supportscripts.postsgenerator import posts_generator
        from createrecords.supportscripts.postlikes import post_likes
        from createrecords.supportscripts.commentsgenerator import comments_generator
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '3', 'message' : str(error)}

    # Loading Environment Variables From ".env" File:S4
    try:
        load_dotenv(dotenv_path = env_file_path_object)
        USERS_COUNT = int(os.getenv('USERS_COUNT', '200'))
        FOLLOWERS_COUNT = int(os.getenv('FOLLOWERS_COUNT', '50'))
        POSTS_COUNT = int(os.getenv('POSTS_COUNT', '100'))
        COMMENTS_COUNT = int(os.getenv('COMMENTS_COUNT', '1000'))
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '4', 'message' : str(error)}

    # Define Folder & File Path:S5
    try:
        database_folder_path = Path(parent_folder_path_object) / 'database'
        database_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '5', 'message' : str(error)}

    # Removing Existing Database File If Present:S6
    try:
        if database_file_path.exists():
            database_file_path.unlink()
            print(f'SUCCESS - Existing Database File Removed: {database_file_path}')
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '6', 'message' : str(error)}

    # Calling "db_table_create" Function:S7
    try:
        db_table_create_backend_response = db_table_create(database_file_path = str(database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : db_table_create_backend_response['file_name'], 'step' : db_table_create_backend_response['step'], 'message' : db_table_create_backend_response['message']}
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '7', 'message' : str(error)}

    # Calling "users_generator" Function:S8
    try:
        users_generator_backend_response = users_generator(database_file_path = str(database_file_path), user_count = int(USERS_COUNT))
        if users_generator_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : users_generator_backend_response['file_name'], 'step' : users_generator_backend_response['step'], 'message' : users_generator_backend_response['message']}
        elif users_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {users_generator_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '8', 'message' : str(error)}

    # Calling "followers_generation" Function:S9
    try:
        followers_generation_backend_response = followers_generation(database_file_path = str(database_file_path), followers_count = int(FOLLOWERS_COUNT))
        if followers_generation_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : followers_generation_backend_response['file_name'], 'step' : followers_generation_backend_response['step'], 'message' : followers_generation_backend_response['message']}
        elif followers_generation_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {followers_generation_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '9', 'message' : str(error)}

    # Calling "posts_generator" Function:S10
    try:
        posts_generator_backend_response = posts_generator(database_file_path = str(database_file_path), post_count = int(POSTS_COUNT))
        if posts_generator_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : posts_generator_backend_response['file_name'], 'step' : posts_generator_backend_response['step'], 'message' : posts_generator_backend_response['message']}
        elif posts_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {posts_generator_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '10', 'message' : str(error)}

    # Calling "post_likes" Function:S11
    try:
        post_likes_backend_response = post_likes(database_file_path = str(database_file_path))
        if post_likes_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : post_likes_backend_response['file_name'], 'step' : post_likes_backend_response['step'], 'message' : post_likes_backend_response['message']}
        elif post_likes_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {post_likes_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '11', 'message' : str(error)}

    # Calling "comments_generator" Function:S12
    try:
        comments_generator_backend_response = comments_generator(database_file_path = str(database_file_path), comment_count = int(COMMENTS_COUNT))
        if comments_generator_backend_response['status'] == 'ERROR':
            return {'status' : 'ERROR', 'file_name' : comments_generator_backend_response['file_name'], 'step' : comments_generator_backend_response['step'], 'message' : comments_generator_backend_response['message']}
        elif comments_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {comments_generator_backend_response['message']}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-Dummy-Records', 'step' : '12', 'message' : str(error)}

    # Return Success:S13
    return {'status' : 'SUCCESS', 'file_name' : 'Create-Dummy-Records', 'step' : '13', 'message' : 'Dummy Records Created Successfully'}
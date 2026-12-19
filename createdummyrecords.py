# Define Main Function
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        import os
        from pathlib import Path
        from dotenv import load_dotenv
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S1] - {str(error)}')

    # Importing User-Defined Functions:S2
    try:
        sys.path.append(str(Path.cwd()))
        from createrecords.dbtablecreate import db_table_create
        from createrecords.usersgenerator import users_generator
        from createrecords.followersgeneration import followers_generation
        from createrecords.postsgenerator import posts_generator
        from createrecords.postlikes import post_likes
        from createrecords.commentsgenerator import comments_generator
        from createrecords.commentlikesgeneration import comment_likes_generator
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S2] - {str(error)}')

    # Creating Database File Path Object And ".env" And Log File Path Object:S3
    try:
        parent_folder_path = Path.cwd()
        env_file_path_object = Path(parent_folder_path) / '.env'
        database_folder_path = Path(parent_folder_path) / 'database'
        dummy_database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
        log_folder_path = Path(parent_folder_path) / 'log'
        log_database_file_path = Path(log_folder_path) / 'ServerLog.db'
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S3] - {str(error)}')

    # Loading Environment Variables From ".env" File:S4
    try:
        load_dotenv(dotenv_path = env_file_path_object)
        USERS_COUNT = int(os.getenv('USERS_COUNT', '1000'))
        FOLLOWERS_COUNT = int(os.getenv('FOLLOWERS_COUNT', '500'))
        POSTS_COUNT = int(os.getenv('POSTS_COUNT', '20000'))
        COMMENTS_COUNT = int(os.getenv('COMMENTS_COUNT', '10000'))
        POST_LIKES_COUNT = int(os.getenv('POST_LIKES_COUNT', '100000'))
        COMMENT_LIKES_COUNT = int(os.getenv('COMMENT_LIKES_COUNT', '100000'))
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S4] - {str(error)}')

    # Removing Existing Database Files If Present:S5
    try:
        if dummy_database_file_path.exists():
            dummy_database_file_path.unlink()
            print(f'SUCCESS - Existing Database File Removed: "{dummy_database_file_path.name}"')
        if log_database_file_path.exists():
            log_database_file_path.unlink()
            print(f'SUCCESS - Existing Log Database File Removed: "{log_database_file_path.name}"')
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S5] - {str(error)}')

    # Calling "db_table_create" Function:S6
    try:
        db_table_create_backend_response = db_table_create(dummy_database_file_path = str(dummy_database_file_path), log_database_file_path = str(log_database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{db_table_create_backend_response['file_name']}:{db_table_create_backend_response['step']}] - {db_table_create_backend_response['message']}")
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S6] - {str(error)}')

    # Calling "users_generator" Function:S7
    try:
        users_generator_backend_response = users_generator(dummy_database_file_path = str(dummy_database_file_path), user_count = int(USERS_COUNT))
        if users_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{users_generator_backend_response['file_name']}:{users_generator_backend_response['step']}] - {users_generator_backend_response['message']}")
        elif users_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {users_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S7] - {str(error)}')

    # Calling "followers_generation" Function:S8
    try:
        followers_generation_backend_response = followers_generation(dummy_database_file_path = str(dummy_database_file_path), followers_count = int(FOLLOWERS_COUNT))
        if followers_generation_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{followers_generation_backend_response['file_name']}:{followers_generation_backend_response['step']}] - {followers_generation_backend_response['message']}")
        elif followers_generation_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {followers_generation_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S8] - {str(error)}')

    # Calling "posts_generator" Function:S9
    try:
        posts_generator_backend_response = posts_generator(dummy_database_file_path = str(dummy_database_file_path), post_count = int(POSTS_COUNT))
        if posts_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{posts_generator_backend_response['file_name']}:{posts_generator_backend_response['step']}] - {posts_generator_backend_response['message']}")
        elif posts_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {posts_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S9] - {str(error)}')

    # Calling "post_likes" Function:S10
    try:
        post_likes_backend_response = post_likes(dummy_database_file_path = str(dummy_database_file_path), post_likes_count = int(POST_LIKES_COUNT))
        if post_likes_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{post_likes_backend_response['file_name']}:{post_likes_backend_response['step']}] - {post_likes_backend_response['message']}")
        elif post_likes_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {post_likes_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S10] - {str(error)}')

    # Calling "comments_generator" Function:S11
    try:
        comments_generator_backend_response = comments_generator(dummy_database_file_path = str(dummy_database_file_path), comment_count = int(COMMENTS_COUNT))
        if comments_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{comments_generator_backend_response['file_name']}:{comments_generator_backend_response['step']}] - {comments_generator_backend_response['message']}")
        elif comments_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {comments_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S11] - {str(error)}')

    # Calling "comment_likes_generator" Function:S12
    try:
        comment_likes_generator_backend_response = comment_likes_generator(database_file_path = str(dummy_database_file_path), comment_likes_count = int(COMMENT_LIKES_COUNT))
        if comment_likes_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{comment_likes_generator_backend_response['file_name']}:{comment_likes_generator_backend_response['step']}] - {comment_likes_generator_backend_response['message']}")
        elif comment_likes_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {comment_likes_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Records:S12] - {str(error)}')

    # Final Success:S13
    print('SUCCESS - Dummy Records Created Successfully')
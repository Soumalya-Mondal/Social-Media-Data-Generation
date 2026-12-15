# Define Dummy Data Create Function
if __name__ == '__main__':
    # Importing Python Module:S1
    try:
        import sys
        import os
        from pathlib import Path
        from dotenv import load_dotenv
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S1] - {str(error)}')

    # Loading Environment Variables From ".env" File:S2
    try:
        load_dotenv()
        USER_COUNT = int(os.getenv('USER_COUNT', '10'))
        FOLLOWERS_COUNT = int(os.getenv('FOLLOWERS_COUNT', '100'))
        POST_COUNT = int(os.getenv('POST_COUNT', '100'))
        COMMENT_COUNT = int(os.getenv('COMMENT_COUNT', '1000'))
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S2] - {str(error)}')

    # Appending System Path & Importing User-Define Function:S3
    try:
        sys.path.append(str(Path.cwd()))
        from dummydatageneration.dbtablecreate import db_table_create
        from dummydatageneration.dummyusersgenerator import dummy_users_generator
        from dummydatageneration.dummyfollowersgeneration import dummy_followers_generation
        from dummydatageneration.dummypostsgenerator import dummy_posts_generator
        from dummydatageneration.dummypostlikes import dummy_post_likes
        from dummydatageneration.dummycommentsgenerator import dummy_comments_generator
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S3] - {str(error)}')

    # Define Folder & File Path:S4
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S4] - {str(error)}')

    # Removing Existing Database File If Present:S5
    try:
        if database_file_path.exists():
            database_file_path.unlink()
            print(f'SUCCESS - Existing Database File Removed: {database_file_path}')
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S5] - {str(error)}')

    # Calling "db_table_create" Function:S6
    try:
        db_table_create_backend_response = db_table_create(database_file_path = str(database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{db_table_create_backend_response['file_name']}:{db_table_create_backend_response['step']}] - {db_table_create_backend_response['message']}")
            sys.exit(1)
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S6] - {str(error)}')

    # Calling "dummy_users_generator" Function:S7
    try:
        dummy_users_generator_backend_response = dummy_users_generator(database_file_path = str(database_file_path), user_count = int(USER_COUNT))
        if dummy_users_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{dummy_users_generator_backend_response['file_name']}:{dummy_users_generator_backend_response['step']}] - {dummy_users_generator_backend_response['message']}")
            sys.exit(1)
        elif dummy_users_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {dummy_users_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S7] - {str(error)}')

    # Calling "dummy_followers_generation" Function:S8
    try:
        dummy_followers_generation_backend_response = dummy_followers_generation(database_file_path = str(database_file_path), followers_count = int(FOLLOWERS_COUNT))
        if dummy_followers_generation_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{dummy_followers_generation_backend_response['file_name']}:{dummy_followers_generation_backend_response['step']}] - {dummy_followers_generation_backend_response['message']}")
            sys.exit(1)
        elif dummy_followers_generation_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {dummy_followers_generation_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S8] - {str(error)}')

    # Calling "dummy_posts_generator" Function:S10
    try:
        dummy_posts_generator_backend_response = dummy_posts_generator(database_file_path = str(database_file_path), post_count = int(POST_COUNT))
        if dummy_posts_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{dummy_posts_generator_backend_response['file_name']}:{dummy_posts_generator_backend_response['step']}] - {dummy_posts_generator_backend_response['message']}")
            sys.exit(1)
        elif dummy_posts_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {dummy_posts_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S10] - {str(error)}')

    # Calling "dummy_post_likes" Function:S12
    try:
        dummy_post_likes_backend_response = dummy_post_likes(database_file_path = str(database_file_path))
        if dummy_post_likes_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{dummy_post_likes_backend_response['file_name']}:{dummy_post_likes_backend_response['step']}] - {dummy_post_likes_backend_response['message']}")
            sys.exit(1)
        elif dummy_post_likes_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {dummy_post_likes_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S12] - {str(error)}')

    # Calling "dummy_comments_generator" Function:S13
    try:
        dummy_comments_generator_backend_response = dummy_comments_generator(database_file_path = str(database_file_path), comment_count = int(COMMENT_COUNT))
        if dummy_comments_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{dummy_comments_generator_backend_response['file_name']}:{dummy_comments_generator_backend_response['step']}] - {dummy_comments_generator_backend_response['message']}")
            sys.exit(1)
        elif dummy_comments_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {dummy_comments_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Dummy-Data-Create:S13] - {str(error)}')
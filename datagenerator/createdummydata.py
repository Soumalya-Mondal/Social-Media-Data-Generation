# Define Create Dummy Data Function
if __name__ == '__main__':
    # Importing Python Module:S1
    try:
        import sys
        import os
        from pathlib import Path
        from dotenv import load_dotenv
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S1] - {str(error)}')

    # Loading Environment Variables From ".env" File:S2
    try:
        load_dotenv()
        USERS_COUNT = int(os.getenv('USERS_COUNT', '200'))
        FOLLOWERS_COUNT = int(os.getenv('FOLLOWERS_COUNT', '50'))
        POSTS_COUNT = int(os.getenv('POSTS_COUNT', '100'))
        COMMENTS_COUNT = int(os.getenv('COMMENTS_COUNT', '1000'))
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S2] - {str(error)}')

    # Appending System Path & Importing User-Define Function:S3
    try:
        sys.path.append(str(Path.cwd()))
        from datagenerator.supportscripts.dbtablecreate import db_table_create
        from datagenerator.supportscripts.usersgenerator import users_generator
        from datagenerator.supportscripts.followersgeneration import followers_generation
        from datagenerator.supportscripts.postsgenerator import posts_generator
        from datagenerator.supportscripts.postlikes import post_likes
        from datagenerator.supportscripts.commentsgenerator import comments_generator
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S3] - {str(error)}')

    # Define Folder & File Path:S4
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S4] - {str(error)}')

    # Removing Existing Database File If Present:S5
    try:
        if database_file_path.exists():
            database_file_path.unlink()
            print(f'SUCCESS - Existing Database File Removed: {database_file_path}')
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S5] - {str(error)}')

    # Calling "db_table_create" Function:S6
    try:
        db_table_create_backend_response = db_table_create(database_file_path = str(database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{db_table_create_backend_response['file_name']}:{db_table_create_backend_response['step']}] - {db_table_create_backend_response['message']}")
            sys.exit(1)
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S6] - {str(error)}')

    # Calling "users_generator" Function:S7
    try:
        users_generator_backend_response = users_generator(database_file_path = str(database_file_path), user_count = int(USERS_COUNT))
        if users_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{users_generator_backend_response['file_name']}:{users_generator_backend_response['step']}] - {users_generator_backend_response['message']}")
            sys.exit(1)
        elif users_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {users_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S7] - {str(error)}')

    # Calling "followers_generation" Function:S8
    try:
        followers_generation_backend_response = followers_generation(database_file_path = str(database_file_path), followers_count = int(FOLLOWERS_COUNT))
        if followers_generation_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{followers_generation_backend_response['file_name']}:{followers_generation_backend_response['step']}] - {followers_generation_backend_response['message']}")
            sys.exit(1)
        elif followers_generation_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {followers_generation_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S8] - {str(error)}')

    # Calling "posts_generator" Function:S10
    try:
        posts_generator_backend_response = posts_generator(database_file_path = str(database_file_path), post_count = int(POSTS_COUNT))
        if posts_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{posts_generator_backend_response['file_name']}:{posts_generator_backend_response['step']}] - {posts_generator_backend_response['message']}")
            sys.exit(1)
        elif posts_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {posts_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S10] - {str(error)}')

    # Calling "post_likes" Function:S12
    try:
        post_likes_backend_response = post_likes(database_file_path = str(database_file_path))
        if post_likes_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{post_likes_backend_response['file_name']}:{post_likes_backend_response['step']}] - {post_likes_backend_response['message']}")
            sys.exit(1)
        elif post_likes_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {post_likes_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S12] - {str(error)}')

    # Calling "comments_generator" Function:S13
    try:
        comments_generator_backend_response = comments_generator(database_file_path = str(database_file_path), comment_count = int(COMMENTS_COUNT))
        if comments_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{comments_generator_backend_response['file_name']}:{comments_generator_backend_response['step']}] - {comments_generator_backend_response['message']}")
            sys.exit(1)
        elif comments_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {comments_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Create-Dummy-Data:S13] - {str(error)}')
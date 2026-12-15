# Define "dummy_posts_generator" Function
def dummy_posts_generator(database_file_path: str, post_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        from faker import Faker
        import sqlite3
        import secrets
        import string
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '2', 'message' : str(error)}

    # Creating Faker Object:S3
    try:
        faker_object = Faker()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '3', 'message' : str(error)}

    # Fetching All "user_id" From "users" Table:S4
    try:
        dummy_posts_generator_db_connection = sqlite3.connect(database_file_path_object)
        dummy_posts_generator_db_cursor = dummy_posts_generator_db_connection.cursor()
        dummy_posts_generator_db_cursor.execute('SELECT user_id FROM users')
        user_id_rows = dummy_posts_generator_db_cursor.fetchall()

        if not user_id_rows:
            dummy_posts_generator_db_connection.close()
            return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '4', 'message' : 'No Users Found In "users" Table'}

        user_id_list = [row[0] for row in user_id_rows]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '4', 'message' : str(error)}

    # Generating Random Post Data And Inserting Into "posts" Table:S5
    try:
        for _ in range(post_count):
            while True:
                generated_post_id = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
                dummy_posts_generator_db_cursor.execute('SELECT 1 FROM posts WHERE post_id = ?', (generated_post_id,))
                if dummy_posts_generator_db_cursor.fetchone() is None:
                    break

            # Generate Random Post Title Text
            post_title = ' '.join(faker_object.words(nb = faker_object.random_int(min = 10, max = 20))).capitalize()

            # Generate Random Post Body Text
            post_body_paragraphs = []
            for _ in range(faker_object.random_int(min = 3, max = 5)):
                post_paragraph = ' '.join(faker_object.words(nb = faker_object.random_int(min = 50, max = 100))).capitalize() + '.'
                post_body_paragraphs.append(post_paragraph)
            post_body = '\n\n'.join(post_body_paragraphs)

            dummy_posts_generator_db_cursor.execute('''
                INSERT INTO posts (
                    post_id,
                    user_id,
                    post_title,
                    post_body,
                    post_visibility,
                    row_created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                generated_post_id,
                secrets.choice(user_id_list),
                post_title,
                post_body,
                secrets.choice(['public', 'followers', 'private']),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        dummy_posts_generator_db_connection.commit()
        dummy_posts_generator_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Dummy-Posts-Generator', 'step' : '5', 'message' : str(error)}

    # Return Success:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Dummy-Posts-Generator', 'step' : '6', 'message' : f'{post_count} Post(s) Generated And Inserted Successfully'}
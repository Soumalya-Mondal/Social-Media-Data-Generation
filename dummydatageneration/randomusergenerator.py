# Define "random_user_generator" Function
def random_user_generator(database_file_path: str, user_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        from faker import Faker
        import sqlite3
        import secrets
        import string
        from argon2 import PasswordHasher
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '2', 'message' : str(error)}

    # Creating Faker Object:S3
    try:
        faker_object = Faker()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '3', 'message' : str(error)}

    # Creating Password Hasher Object:S4
    try:
        password_hasher = PasswordHasher(
            time_cost = 3,
            memory_cost = 65536,
            parallelism = 4,
            hash_len = 32,
            salt_len = 16
        )
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '4', 'message' : str(error)}

    # Generating Random User Data And Inserting Into "user_details" Table:S5
    try:
        random_user_generator_db_connection = sqlite3.connect(database_file_path_object)
        random_user_generator_db_cursor = random_user_generator_db_connection.cursor()

        for _ in range(user_count):
            while True:
                generated_user_id = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
                random_user_generator_db_cursor.execute('SELECT 1 FROM user_details WHERE user_id = ?', (generated_user_id,))
                if random_user_generator_db_cursor.fetchone() is None:
                    break

            random_user_generator_db_cursor.execute('''
                INSERT INTO user_details (
                    user_id,
                    user_name,
                    user_age,
                    user_email,
                    user_password_hash,
                    user_address,
                    user_city,
                    user_country,
                    row_inserted_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                generated_user_id,
                faker_object.name(),
                faker_object.random_int(min = 18, max = 60),
                faker_object.email(),
                password_hasher.hash(generated_user_id),
                faker_object.street_address(),
                faker_object.city(),
                faker_object.country(),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        random_user_generator_db_connection.commit()
        random_user_generator_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '5', 'message' : str(error)}

    # Return Success:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Random-User-Generator', 'step' : '6', 'message' : f'{user_count} User(s) Generated And Inserted Successfully'}
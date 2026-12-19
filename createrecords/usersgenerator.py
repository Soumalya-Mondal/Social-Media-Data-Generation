# Define "users_generator" Function
def users_generator(dummy_database_file_path: str, user_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        from faker import Faker
        import sqlite3
        import secrets
        import string
        import gc
        from argon2 import PasswordHasher
        import pycountry
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        dummy_database_file_path_object = Path(dummy_database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '2', 'message' : str(error)}

    # Creating Faker Object And Password Hasher Object:S3
    try:
        faker_object = Faker()
        password_hasher = PasswordHasher(
            time_cost = 3,
            memory_cost = 65536,
            parallelism = 4,
            hash_len = 32,
            salt_len = 16
        )
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '3', 'message' : str(error)}

    # Generating Random User Data And Inserting Into "users" Table:S4
    try:
        users_generator_db_connection = sqlite3.connect(dummy_database_file_path_object)
        users_generator_db_cursor = users_generator_db_connection.cursor()
        for _ in range(user_count):
            while True:
                generated_user_id = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(16))
                users_generator_db_cursor.execute('SELECT 1 FROM users WHERE user_id = ?', (generated_user_id,))
                if users_generator_db_cursor.fetchone() is None:
                    break
            users_generator_db_cursor.execute('''
                INSERT INTO users (
                    user_id,
                    user_email,
                    user_password_hash,
                    user_is_verified,
                    user_account_status,
                    row_created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                generated_user_id,
                faker_object.email(),
                password_hasher.hash(generated_user_id),
                secrets.choice(['true', 'false']),
                secrets.choice(['active', 'suspended', 'deleted']),
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        users_generator_db_connection.commit()
        users_generator_db_connection.close()
        print(f'SUCCESS - {user_count} User(s) Records Generated And Inserted Successfully')
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '4', 'message' : str(error)}

    # Fetching All "user_id" From "users" Table:S5
    try:
        fetch_users_db_connection = sqlite3.connect(dummy_database_file_path_object)
        fetch_users_db_cursor = fetch_users_db_connection.cursor()
        fetch_users_db_cursor.execute('SELECT user_id FROM users')
        fetched_user_id_list = [row[0] for row in fetch_users_db_cursor.fetchall()]
        fetch_users_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '5', 'message' : str(error)}

    # Generating Random Profile Data And Inserting Into "profiles" Table:S6
    try:
        profiles_insert_db_connection = sqlite3.connect(dummy_database_file_path_object)
        profiles_insert_db_cursor = profiles_insert_db_connection.cursor()

        for profile_user_id in fetched_user_id_list:
            # Generating Birth Month And Birth Year
            profile_birth_month = faker_object.random_int(min = 1, max = 12)
            profile_birth_year = faker_object.random_int(min = 1900, max = 2024)
            # Generating Birth Day According To Month And Leap Year
            if profile_birth_month == 2:
                is_leap_year = (profile_birth_year % 4 == 0 and profile_birth_year % 100 != 0) or (profile_birth_year % 400 == 0)
                profile_birth_day = faker_object.random_int(min = 1, max = 29 if is_leap_year else 28)
            elif profile_birth_month in (4, 6, 9, 11):
                profile_birth_day = faker_object.random_int(min = 1, max = 30)
            else:
                profile_birth_day = faker_object.random_int(min = 1, max = 31)

            # Generating "user_country", "user_country_code", "user_city" And "user_city_code"
            city_generation_attempt_count = 0
            while city_generation_attempt_count < 100:
                city_generation_attempt_count += 1
                try:
                    generated_country = faker_object.country()
                    generated_country_code = pycountry.countries.lookup(generated_country).alpha_3
                    generated_city_object = secrets.choice(list(pycountry.subdivisions))
                    generated_city = generated_city_object.name
                    generated_city_code = generated_city_object.code
                    if not generated_country or not generated_country_code or not generated_city or not generated_city_code:
                        continue
                    if generated_country == 'Unknown' or generated_country_code == 'Unknown' or generated_city == 'Unknown' or generated_city_code == 'Unknown':
                        continue
                    break
                except Exception:
                    continue
            else:
                generated_country = 'Unknown'
                generated_country_code = 'Unknown'
                generated_city = 'Unknown'
                generated_city_code = 'Unknown'

            profiles_insert_db_cursor.execute('''
                INSERT INTO profiles (
                    user_id,
                    user_first_name,
                    user_last_name,
                    user_birth_day,
                    user_birth_month,
                    user_birth_year,
                    user_address,
                    user_country,
                    user_country_code,
                    user_city,
                    user_city_code,
                    user_bio,
                    row_created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                profile_user_id,
                faker_object.first_name() or 'Unknown',
                faker_object.last_name() or 'Unknown',
                profile_birth_day,
                profile_birth_month,
                profile_birth_year,
                faker_object.street_address() or 'Unknown',
                generated_country,
                generated_country_code,
                generated_city,
                generated_city_code,
                faker_object.text(max_nb_chars = 200).replace('\n', ' ') or 'Unknown',
                datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
            ))
        profiles_insert_db_connection.commit()
        profiles_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '6', 'message' : str(error)}

    # Deleting "fetched_user_id_list" To Free Up Memory:S7
    try:
        del fetched_user_id_list
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Users-Generator', 'step' : '7', 'message' : str(error)}

    # Return Success:S8
    return {'status' : 'SUCCESS', 'file_name' : 'Users-Generator', 'step' : '8', 'message' : f'{user_count} Profile(s) Records Generated And Inserted Successfully'}
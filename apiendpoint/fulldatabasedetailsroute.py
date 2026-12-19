# Define "full_database_details_route_function" Function
def full_database_details_route_function(database_file_path: str) -> dict:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '2', 'message' : str(error)}

    # Connecting To Database And Fetching All User Identifiers:S3
    try:
        full_database_details_db_connection = sqlite3.connect(database_file_path_object)
        full_database_details_db_cursor = full_database_details_db_connection.cursor()
        user_id_rows = full_database_details_db_cursor.execute('SELECT user_id FROM users').fetchall()
        full_database_details_db_connection.close()
        user_id_list = [user_id_row[0] for user_id_row in user_id_rows if user_id_row[0] is not None]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '3', 'message' : str(error)}

    # Building Full Database Details Response For Each User:S4
    try:
        user_details_list = []
        for user_id in user_id_list:
            user_id = str(user_id)

            # Fetching User Full Profile Details
            full_profile_rows = []
            try:
                full_profile_db_connection = sqlite3.connect(database_file_path_object)
                full_profile_db_cursor = full_profile_db_connection.cursor()
                full_profile_rows = full_profile_db_cursor.execute('''
                    SELECT
                        u.user_id,
                        u.user_email,
                        u.user_is_verified,
                        u.user_account_status,
                        p.user_first_name,
                        p.user_last_name,
                        p.user_name,
                        p.user_birth_date,
                        p.user_address,
                        p.user_country,
                        p.user_country_code,
                        p.user_city,
                        p.user_city_code,
                        p.user_bio
                    FROM users AS u
                    JOIN profiles AS p ON p.user_id = u.user_id
                    WHERE u.user_id = ?
                ''', (user_id,)).fetchall()
                full_profile_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching Follow User Names And Count
            following_user_name_rows = []
            followed_user_name_rows = []
            try:
                follow_db_connection = sqlite3.connect(database_file_path_object)
                follow_db_cursor = follow_db_connection.cursor()
                follow_rows = follow_db_cursor.execute('''
                    SELECT
                        f.follower_user_id,
                        f.following_user_id,
                        pr_follower.user_first_name AS follower_first_name,
                        pr_follower.user_last_name AS follower_last_name,
                        pr_following.user_first_name AS following_first_name,
                        pr_following.user_last_name AS following_last_name
                    FROM follows AS f
                    LEFT JOIN profiles AS pr_follower ON pr_follower.user_id = f.follower_user_id
                    LEFT JOIN profiles AS pr_following ON pr_following.user_id = f.following_user_id
                    WHERE f.follower_user_id = ? OR f.following_user_id = ?
                ''', (user_id, user_id)).fetchall()
                follow_db_connection.close()
                for follow_row in follow_rows:
                    if follow_row[0] == user_id:
                        following_user_name_rows.append((follow_row[1], follow_row[4], follow_row[5]))
                    if follow_row[1] == user_id:
                        followed_user_name_rows.append((follow_row[0], follow_row[2], follow_row[3]))
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching User Post Details And Count
            user_post_detail_rows = []
            try:
                posts_db_connection = sqlite3.connect(database_file_path_object)
                posts_db_cursor = posts_db_connection.cursor()
                user_post_detail_rows = posts_db_cursor.execute('''
                    SELECT
                        p.post_id,
                        p.post_title,
                        p.post_body,
                        p.post_visibility,
                        COUNT(DISTINCT CASE WHEN l.like_status = 'Like' THEN l.id END) AS post_like_counts,
                        COUNT(DISTINCT CASE WHEN l.like_status = 'Dislike' THEN l.id END) AS post_dislike_counts,
                        COUNT(DISTINCT c.comment_id) AS post_comment_counts
                    FROM posts AS p
                    LEFT JOIN likes AS l ON l.post_id = p.post_id
                    LEFT JOIN comments AS c ON c.post_id = p.post_id
                    WHERE p.user_id = ?
                    GROUP BY p.post_id
                ''', (user_id,)).fetchall()
                posts_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching Post Reaction User Names
            post_reaction_user_name_rows = []
            try:
                post_reaction_names_db_connection = sqlite3.connect(database_file_path_object)
                post_reaction_names_db_cursor = post_reaction_names_db_connection.cursor()
                post_reaction_user_name_rows = post_reaction_names_db_cursor.execute('''
                    SELECT
                        l.post_id,
                        l.like_status,
                        l.user_id,
                        pr.user_first_name,
                        pr.user_last_name
                    FROM likes AS l
                    JOIN profiles AS pr ON pr.user_id = l.user_id
                    JOIN posts AS p ON p.post_id = l.post_id
                    WHERE p.user_id = ? AND l.like_status IN ('Like', 'Dislike')
                ''', (user_id,)).fetchall()
                post_reaction_names_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching Post Comment Details
            post_comment_rows = []
            try:
                post_comments_db_connection = sqlite3.connect(database_file_path_object)
                post_comments_db_cursor = post_comments_db_connection.cursor()
                post_comment_rows = post_comments_db_cursor.execute('''
                    SELECT
                        c.comment_id,
                        c.post_id,
                        c.comment_content,
                        pr.user_first_name,
                        pr.user_last_name
                    FROM comments AS c
                    JOIN profiles AS pr ON pr.user_id = c.user_id
                    JOIN posts AS p ON p.post_id = c.post_id
                    WHERE p.user_id = ?
                ''', (user_id,)).fetchall()
                post_comments_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching Post Comment Reaction Counts
            comment_reaction_counts = {}
            try:
                comment_reaction_counts_db_connection = sqlite3.connect(database_file_path_object)
                comment_reaction_counts_db_cursor = comment_reaction_counts_db_connection.cursor()
                comment_id_list = [post_comment_row[0] for post_comment_row in post_comment_rows if post_comment_row[0] is not None]
                if comment_id_list:
                    placeholders = ', '.join('?' * len(comment_id_list))
                    comment_reaction_count_rows = comment_reaction_counts_db_cursor.execute(f'''
                        SELECT
                            comment_id,
                            like_status,
                            COUNT(*) AS reaction_count
                        FROM comment_likes
                        WHERE comment_id IN ({placeholders})
                        GROUP BY comment_id, like_status
                    ''', tuple(comment_id_list)).fetchall()
                    comment_reaction_counts_db_connection.close()
                    for comment_reaction_count_row in comment_reaction_count_rows:
                        comment_reaction_id = comment_reaction_count_row[0]
                        comment_reaction_status = comment_reaction_count_row[1]
                        comment_reaction_count = comment_reaction_count_row[2]
                        if comment_reaction_id not in comment_reaction_counts:
                            comment_reaction_counts[comment_reaction_id] = {}
                        comment_reaction_counts[comment_reaction_id][comment_reaction_status] = int(comment_reaction_count)
                else:
                    comment_reaction_counts_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Fetching Post Comment Reaction User Names
            post_comment_reaction_user_name_rows = []
            try:
                comment_reaction_names_db_connection = sqlite3.connect(database_file_path_object)
                comment_reaction_names_db_cursor = comment_reaction_names_db_connection.cursor()
                if comment_id_list:
                    placeholders = ', '.join('?' * len(comment_id_list))
                    post_comment_reaction_user_name_rows = comment_reaction_names_db_cursor.execute(f'''
                        SELECT
                            cl.comment_id,
                            cl.like_status,
                            cl.user_id,
                            pr.user_first_name,
                            pr.user_last_name
                        FROM comment_likes AS cl
                        JOIN profiles AS pr ON pr.user_id = cl.user_id
                        WHERE cl.comment_id IN ({placeholders})
                    ''', tuple(comment_id_list)).fetchall()
                comment_reaction_names_db_connection.close()
            except Exception as error:
                raise RuntimeError(str(error))

            # Building Full Profile Response Data
            if full_profile_rows:
                full_profile_response_data = {
                    'user_profile_details' : {
                        'user_id' : str(full_profile_rows[0][0] or 'Unknown'),
                        'user_email' : str(full_profile_rows[0][1] or 'default@default.com'),
                        'user_is_verified' : (str(full_profile_rows[0][2]).lower() == 'true') if full_profile_rows[0][2] is not None else False,
                        'user_account_status' : str(full_profile_rows[0][3] or 'active'),
                        'user_first_name' : str(full_profile_rows[0][4] or 'Unknown'),
                        'user_last_name' : str(full_profile_rows[0][5] or 'Unknown'),
                        'user_name' : str(full_profile_rows[0][6] or 'Unknown'),
                        'user_birth_date' : str(full_profile_rows[0][7] or '01-Jan-1900'),
                        'user_address' : str(full_profile_rows[0][8] or 'Unknown'),
                        'user_country' : str(full_profile_rows[0][9] or 'Unknown'),
                        'user_country_code' : str(full_profile_rows[0][10] or 'Unknown'),
                        'user_city' : str(full_profile_rows[0][11] or 'Unknown'),
                        'user_city_code' : str(full_profile_rows[0][12] or 'Unknown'),
                        'user_bio' : str(full_profile_rows[0][13] or 'Unknown')
                    },
                    'user_follow_details' : {
                        'following_count' : int(len(following_user_name_rows) or 0),
                        'following_user_details' : [
                            {
                                'following_user_id' : following_user_name_row[0],
                                'following_user_name' : f"{(following_user_name_row[1] or 'Unknown').title()} {(following_user_name_row[2] or 'Unknown').title()}"
                            }
                            for following_user_name_row in following_user_name_rows
                        ],
                        'followed_count' : int(len(followed_user_name_rows) or 0),
                        'followed_user_details' : [
                            {
                                'followed_user_id' : followed_user_name_row[0],
                                'followed_user_name' : f"{(followed_user_name_row[1] or 'Unknown').title()} {(followed_user_name_row[2] or 'Unknown').title()}"
                            }
                            for followed_user_name_row in followed_user_name_rows
                        ]
                    },
                    'user_posts_details' : {
                        'post_counts' : int(len(user_post_detail_rows) or 0),
                        'user_post_details' : [
                            {
                                'post_title' : str(user_post_detail_row[1] or 'Unknown'),
                                'post_body' : str(user_post_detail_row[2] or 'Unknown'),
                                'post_visibility' : str(user_post_detail_row[3] or 'Unknown'),
                                'post_like_counts' : int(user_post_detail_row[4] or 0),
                                'post_like_user_details' : [
                                    {
                                        'post_like_user_id' : post_reaction_user_name_row[2],
                                        'post_like_user_name' : f"{(post_reaction_user_name_row[3] or 'Unknown').title()} {(post_reaction_user_name_row[4] or 'Unknown').title()}"
                                    }
                                    for post_reaction_user_name_row in post_reaction_user_name_rows
                                    if post_reaction_user_name_row[0] == user_post_detail_row[0]
                                    and post_reaction_user_name_row[1] == 'Like'
                                ],
                                'post_dislike_counts' : int(user_post_detail_row[5] or 0),
                                'post_dislike_user_details' : [
                                    {
                                        'post_dislike_user_id' : post_reaction_user_name_row[2],
                                        'post_dislike_user_name' : f"{(post_reaction_user_name_row[3] or 'Unknown').title()} {(post_reaction_user_name_row[4] or 'Unknown').title()}"
                                    }
                                    for post_reaction_user_name_row in post_reaction_user_name_rows
                                    if post_reaction_user_name_row[0] == user_post_detail_row[0]
                                    and post_reaction_user_name_row[1] == 'Dislike'
                                ],
                                'post_comments_details' : {
                                    'post_comment_counts' : int(user_post_detail_row[6] or 0),
                                    'post_comment_details' : {
                                        'post_comment' : [
                                            {
                                                'post_comment_content' : str(post_comment_row[2] or 'Unknown'),
                                                'post_comment_user_name' : f"{(post_comment_row[3] or 'Unknown').title()} {(post_comment_row[4] or 'Unknown').title()}",
                                                'post_comment_like_counts' : int(comment_reaction_counts.get(post_comment_row[0], {}).get('Like', 0)),
                                                'post_comment_like_user_details' : [
                                                    {
                                                        'post_comment_like_user_id' : post_comment_reaction_user_name_row[2],
                                                        'post_comment_like_user_name' : f"{(post_comment_reaction_user_name_row[3] or 'Unknown').title()} {(post_comment_reaction_user_name_row[4] or 'Unknown').title()}"
                                                    }
                                                    for post_comment_reaction_user_name_row in post_comment_reaction_user_name_rows
                                                    if post_comment_reaction_user_name_row[0] == post_comment_row[0]
                                                    and post_comment_reaction_user_name_row[1] == 'Like'
                                                ],
                                                'post_comment_dislike_counts' : int(comment_reaction_counts.get(post_comment_row[0], {}).get('Dislike', 0)),
                                                'post_comment_dislike_user_details' : [
                                                    {
                                                        'post_comment_dislike_user_id' : post_comment_reaction_user_name_row[2],
                                                        'post_comment_dislike_user_name' : f"{(post_comment_reaction_user_name_row[3] or 'Unknown').title()} {(post_comment_reaction_user_name_row[4] or 'Unknown').title()}"
                                                    }
                                                    for post_comment_reaction_user_name_row in post_comment_reaction_user_name_rows
                                                    if post_comment_reaction_user_name_row[0] == post_comment_row[0]
                                                    and post_comment_reaction_user_name_row[1] == 'Dislike'
                                                ]
                                            }
                                            for post_comment_row in post_comment_rows
                                            if post_comment_row[1] == user_post_detail_row[0]
                                        ]
                                    }
                                }
                            }
                            for user_post_detail_row in user_post_detail_rows
                        ]
                    }
                }
            else:
                full_profile_response_data = {
                    'user_profile_details' : {
                        'user_id' : 'Unknown',
                        'user_email' : 'default@default.com',
                        'user_is_verified' : False,
                        'user_account_status' : 'active',
                        'user_first_name' : 'Unknown',
                        'user_last_name' : 'Unknown',
                        'user_name' : 'Unknown',
                        'user_birth_date' : '01-Jan-1900',
                        'user_address' : 'Unknown',
                        'user_country' : 'Unknown',
                        'user_country_code' : 'Unknown',
                        'user_city' : 'Unknown',
                        'user_city_code' : 'Unknown',
                        'user_bio' : 'Unknown'
                    },
                    'user_follow_details' : {
                        'following_count' : int(len(following_user_name_rows) or 0),
                        'following_user_details' : [],
                        'followed_count' : int(len(followed_user_name_rows) or 0),
                        'followed_user_details' : []
                    },
                    'user_posts_details' : {
                        'post_counts' : int(len(user_post_detail_rows) or 0),
                        'user_post_details' : []
                    }
                }
            user_details_list.append(full_profile_response_data)
        full_database_details_route_function_response_data = {'records' : {'user_details' : user_details_list}}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '4', 'message' : str(error)}

    # Returning JSON Response:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Full-Database-Details-Route-Function', 'step' : '5', 'message' : full_database_details_route_function_response_data}

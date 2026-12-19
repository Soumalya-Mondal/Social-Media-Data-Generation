# Define "write_server_log" Function
def write_server_log(log_database_file_path: str, request_method: str, request_http_headers: str, request_path: str, request_parameter: str, response_status_code: int, response_http_headers: str, response_size_in_bytes: int, client_ip: str) -> dict[str, str] | None:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Write-Server-Log', 'step' : '1', 'message' : str(error)}

    # Creating Log Database File Path Object:S2
    try:
        log_database_file_path_object = Path(log_database_file_path)
        current_timestamp = datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata')).isoformat()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Write-Server-Log', 'step' : '2', 'message' : str(error)}

    # Inserting Server Log Into "server_log" Table:S3
    try:
        log_db_connection = sqlite3.connect(log_database_file_path_object)
        log_db_cursor = log_db_connection.cursor()
        log_db_cursor.execute('''
            INSERT INTO server_log (
                method,
                request_http_headers,
                endpoint,
                parameter,
                status_code,
                response_http_headers,
                response_size_in_bytes,
                client_ip,
                row_inserted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (request_method, request_http_headers, request_path, request_parameter, response_status_code, response_http_headers, int(response_size_in_bytes), client_ip, current_timestamp))
        log_db_connection.commit()
        log_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Write-Server-Log', 'step' : '3', 'message' : str(error)}
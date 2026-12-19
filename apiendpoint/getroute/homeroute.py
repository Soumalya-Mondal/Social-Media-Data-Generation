# Define "home_route_function" Function
def home_route_function() -> dict:
    # Importing Python Modules:S1
    try:
        import platform
        import psutil
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Home-Route-Function', 'step' : '1', 'message' : str(error)}

    # Building System Information:S2
    try:
        total_ram_bytes = psutil.virtual_memory().total
        total_storage_bytes = psutil.disk_usage('/').total
        # Building Home Route Response
        system_info = {
            'cpu_count' : psutil.cpu_count(),
            'total_ram' : f'{total_ram_bytes / (1024 ** 3):.2f} GB',
            'total_storage' : f'{total_storage_bytes / (1024 ** 3):.2f} GB',
            'os' : platform.platform()
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Home-Route-Function', 'step' : '2', 'message' : str(error)}

    # Returning JSON Response:S3
    return {'status' : 'SUCCESS', 'file_name' : 'Home-Route-Function', 'step' : '3', 'message' : 'Welcome To Social Media Data Generation API', 'system_info' : system_info}

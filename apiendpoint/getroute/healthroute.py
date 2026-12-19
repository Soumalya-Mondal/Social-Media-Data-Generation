# Define "health_route_function" Function
def health_route_function() -> dict:
    # Importing Python Modules:S1
    try:
        import platform
        import psutil
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Health-Route-Function', 'step' : '1', 'message' : str(error)}

    # Building System Information:S2
    try:
        virtual_memory = psutil.virtual_memory()
        disk_usage = psutil.disk_usage('/')
        system_info = {
            'os' : platform.platform(),
            'architecture' : platform.machine(),
            'cpu_count' : psutil.cpu_count(),
            'cpu_temp' : float(next(iter(psutil.sensors_temperatures().values()))[0].current) if psutil.sensors_temperatures() else 'Unknown',
            'total_memory_in_bytes' : int(virtual_memory.total),
            'used_memory_in_bytes' : int(virtual_memory.used),
            'free_memory_in_bytes' : int(virtual_memory.total - virtual_memory.used),
            'total_storage_in_bytes' : int(disk_usage.total),
            'used_storage_in_bytes' : int(disk_usage.used),
            'free_storage_in_bytes' : int(disk_usage.total - disk_usage.used)
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Health-Route-Function', 'step' : '2', 'message' : str(error)}

    # Returning JSON Response:S3
    return {'status' : 'SUCCESS', 'file_name' : 'Health-Route-Function', 'step' : '3', 'message' : system_info}
def success_response(message, data=None, status_code=200):
    return {
        "success": True,
        "message": message,
        "data": data,
        "status_code": status_code
    }
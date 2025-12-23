from fastapi.responses import JSONResponse


# Success Response
def success_response(data: dict = None, status: int = 200, msg: str = None):
    return JSONResponse(
        status_code=status, content={"status": status, "msg": msg, "data": data}
    )


# Error Response
def error_response(status: int = 404, error: str = None):
    return JSONResponse(status_code=status, content={"status": status, "error": error})

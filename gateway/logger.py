from fastapi import Request
from gateway.db import insert_log

async def log_requests(request: Request, call_next):
    response = await call_next(request)
    api_key = request.headers.get("x-api-key", "anonymous")
    insert_log(
        api_key=api_key,
        endpoint=request.url.path,
        method=request.method,
        status_code=response.status_code,
    )
    return response
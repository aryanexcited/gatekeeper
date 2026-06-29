from fastapi import Header, HTTPException, Depends
from gateway.db import get_key_record
from gateway.rate_limiter import check_rate_limit

async def require_api_key(x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key missing")
    record = get_key_record(x_api_key)
    if not record:
        raise HTTPException(status_code=401, detail="Invalid API key")
    allowed = check_rate_limit(x_api_key, record["rate_limit"], record["window_seconds"])
    if not allowed:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    return record


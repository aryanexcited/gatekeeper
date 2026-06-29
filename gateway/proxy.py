import httpx
from fastapi import Request, HTTPException
from gateway.config import BACKEND_URLS

async def proxy_request(service: str, path: str, request: Request):
    base_url = BACKEND_URLS.get(service)
    if not base_url:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")
    
    url = f"{base_url}/{path}"

    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in ("host", "x-api-key")
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            backend_res = await client.request(
                method = request.method,
                url=url,
                headers=headers,
                content=await request.body(),
                params=request.query_params,
            )
            return backend_res
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Backend service timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Backend service unavailable")
from fastapi import FastAPI, Depends, Request
from fastapi.responses import Response
from gateway.auth import require_api_key
from gateway.proxy import proxy_request
from fastapi.middleware.cors import CORSMiddleware
from gateway.logger import log_requests
from gateway.admin import router as admin_router

app = FastAPI(title="Gatekeeper")

app.middleware("http")(log_requests)
app.include_router(admin_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/secure-ping")
def secure_ping(record = Depends(require_api_key)):
    return {"message": "authenticated", "owner": record["owner"]}

@app.api_route("/linkstat/{path:path}", methods=["GET", "POST", "DELETE"])
async def linkstat_proxy(path: str, request: Request, record=Depends(require_api_key)):
    backend_res = await proxy_request("linkstat", path, request)
    return Response(
        content = backend_res.content,
        status_code=backend_res.status_code,
        media_type=backend_res.headers.get("content-type"),
    )

@app.api_route("/dummy/{path:path}", methods=["GET", "POST", "DELETE"])
async def dummy_proxy(path: str, request: Request, record=Depends(require_api_key)):
    backend_res = await proxy_request("dummy", path, request)
    return Response(
        content=backend_res.content,
        status_code=backend_res.status_code,
        media_type=backend_res.headers.get("content-type"),
    )
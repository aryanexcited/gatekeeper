from fastapi import APIRouter
from gateway.db import get_stats

router = APIRouter()

@router.get("/admin/stats")
def stats():
    return {
        "stats": get_stats()
    }
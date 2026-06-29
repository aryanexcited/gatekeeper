import os
from dotenv import load_dotenv

load_dotenv

BACKEND_URLS = {
    "linkstat": os.getenv("LINKSTAT_URL", "https://linkstat-api.onrender.com"),
    "dummy": os.getenv("DUMMY_URL", "http://localhost:8002"),
}
import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.getenv("DATABASE_URL")  # e.g. postgresql://user:pass@localhost:5432/cerberus

def get_key_record(key: str):
    with psycopg.connect(DB_URL, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT key, owner, rate_limit, window_seconds FROM api_keys WHERE key = %s",
                (key,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            return {
                "key": row[0],
                "owner": row[1],
                "rate_limit": row[2],
                "window_seconds": row[3],
            }
        
def insert_log(api_key: str, endpoint: str, method: str, status_code: int):
    with psycopg.connect(DB_URL, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO request_logs(api_key, endpoint, method, status_code)
                VALUES(%s, %s, %s, %s)
                """,
                (api_key, endpoint, method, status_code),
            )

def get_stats():
    with psycopg.connect(DB_URL, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 
                    api_key,
                    COUNT(*) as total_requests,
                    COUNT(*) FILTER (WHERE status_code = 200) as successful,
                    COUNT(*) FILTER (WHERE status_code = 401) as unauthorized,
                    COUNT(*) FILTER (WHERE status_code = 429) as rate_limited,
                    MAX(timestamp) as last_seen
                FROM request_logs
                GROUP BY api_key
                ORDER BY total_requests DESC
                """
            )
            rows = cur.fetchall()
            return [
                {
                    "api_key": row[0],
                    "total_requests": row[1],
                    "successful": row[2],
                    "unauthorized": row[3],
                    "rate_limited": row[4],
                    "last_seen": row[5].isoformat() if row[5] else None,
                }
                for row in rows
            ]
import time,math

buckets = {}

def check_rate_limit(key: str, capacity: int, window_seconds: int) -> bool:
    refill_rate = capacity/window_seconds
    now = time.monotonic()
    bucket = buckets.setdefault(key, {"tokens": float(capacity), "last_refill": now})
    elapsed = now - bucket["last_refill"]
    bucket["tokens"] = min(float(capacity), bucket["tokens"] + elapsed * refill_rate)
    bucket["last_refill"] = now
    if math.floor(bucket["tokens"]) >= 1:
        bucket["tokens"] -= 1
        return True
    return False

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from gateway.rate_limiter import check_rate_limit

for i in range(8):
    result = check_rate_limit("demo", capacity=5, window_seconds=60)
    print(f"Request{i+1}: {'allowed' if result else 'blocked'}")
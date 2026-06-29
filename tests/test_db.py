import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from gateway.db import get_key_record

print(get_key_record("test-key-low"))   # expect a dict with owner 'alice'
print(get_key_record("nonsense-key"))   # expect None
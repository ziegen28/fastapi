import os
import redis
import json
from fastapi import HTTPException

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# ---------------- CACHE ----------------
def get_cache(key: str):
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None

def set_cache(key: str, value, expire: int = 300):
    redis_client.set(key, json.dumps(value), ex=expire)

def clear_cache(key: str):
    redis_client.delete(key)

import os
import redis
import json
from fastapi import HTTPException

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# ---------------- CACHE ----------------
def get_cache(key: str):
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None

def set_cache(key: str, value, expire: int = 300):
    redis_client.set(key, json.dumps(value), ex=expire)

def clear_cache(key: str):
    redis_client.delete(key)

# ---------------- RATE LIMIT ----------------
def rate_limit(key: str, limit: int = 10, period: int = 60):
    """
    key: unique user identifier (e.g., IP or API key)
    limit: max requests allowed
    period: in seconds
    """
    current = redis_client.get(key)
    if current:
        if int(current) >= limit:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        else:
            redis_client.incr(key)
    else:
        # set initial count with expiration
        redis_client.set(key, 1, ex=period)

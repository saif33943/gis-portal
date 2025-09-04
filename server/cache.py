import redis
import json
import hashlib
from typing import Optional, Any, Dict
import os

# Redis connection
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    db=0,
    decode_responses=True
)

def generate_cache_key(data: Any) -> str:
    """Generate a cache key from data"""
    if isinstance(data, dict):
        data_str = json.dumps(data, sort_keys=True)
    else:
        data_str = str(data)
    return hashlib.md5(data_str.encode()).hexdigest()

def cache_get(key: str) -> Optional[Dict]:
    """Get data from cache"""
    try:
        data = redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception:
        return None

def cache_set(key: str, data: Dict, expire_seconds: int = 300) -> bool:
    """Set data in cache with expiration"""
    try:
        redis_client.setex(key, expire_seconds, json.dumps(data))
        return True
    except Exception:
        return False

def cache_query_result(query: str, result: Dict, expire_seconds: int = 600) -> bool:
    """Cache search query results"""
    key = f"query:{generate_cache_key(query)}"
    return cache_set(key, result, expire_seconds)

def get_cached_query_result(query: str) -> Optional[Dict]:
    """Get cached search query results"""
    key = f"query:{generate_cache_key(query)}"
    return cache_get(key)

def cache_parsed_query(query: str, parsed: Dict, expire_seconds: int = 3600) -> bool:
    """Cache parsed query for reuse"""
    key = f"parsed:{generate_cache_key(query)}"
    return cache_set(key, parsed, expire_seconds)

def get_cached_parsed_query(query: str) -> Optional[Dict]:
    """Get cached parsed query"""
    key = f"parsed:{generate_cache_key(query)}"
    return cache_get(key)

def invalidate_cache_pattern(pattern: str) -> int:
    """Invalidate cache entries matching pattern"""
    try:
        keys = redis_client.keys(pattern)
        if keys:
            return redis_client.delete(*keys)
        return 0
    except Exception:
        return 0

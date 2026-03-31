import json
from typing import Any

import redis

from app.core.config import settings

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True,
)


def get_cached(key: str) -> Any | None:
    """Get cached value from Redis."""
    try:
        data = redis_client.get(key)
        if data:
            return json.loads(data)
    except (redis.ConnectionError, redis.TimeoutError):
        pass
    return None


def set_cached(key: str, value: Any, ttl: int = 300) -> None:
    """Set cached value in Redis with TTL in seconds."""
    try:
        redis_client.setex(key, ttl, json.dumps(value))
    except (redis.ConnectionError, redis.TimeoutError):
        pass


def invalidate_cache(pattern: str) -> None:
    """Invalidate all cache keys matching a pattern."""
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
    except (redis.ConnectionError, redis.TimeoutError):
        pass

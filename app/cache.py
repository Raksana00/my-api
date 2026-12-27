import json
import logging
import os
import time

import redis

TTL = 60
REDIS_URL = os.getenv("REDIS_URL")
client = (
    redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2, socket_connect_timeout=2)
    if REDIS_URL else None
)
_memory: dict[str, tuple[float, str]] = {}
_version = 0
log = logging.getLogger(__name__)


def backend() -> str:
    if not client:
        return "memory"
    try:
        client.ping()
        return "redis"
    except redis.RedisError:
        return "redis-unavailable"


def make_key(suffix: str) -> str:
    version = _version
    if client:
        try:
            version = client.get("eq:version") or 0
        except redis.RedisError:
            log.warning("Redis unavailable")
    return f"eq:{version}:{suffix}"


def get(key: str):
    if client:
        try:
            value = client.get(key)
        except redis.RedisError:
            return None
    else:
        expires, value = _memory.get(key, (0, None))
        if expires < time.monotonic():
            value = None
    return json.loads(value) if value else None


def put(key: str, data) -> None:
    value = json.dumps(data)
    if client:
        try:
            client.setex(key, TTL, value)
        except redis.RedisError:
            log.warning("Redis unavailable")
    else:
        if len(_memory) > 1000:
            _memory.clear()
        _memory[key] = (time.monotonic() + TTL, value)


def invalidate() -> None:
    global _version
    _version += 1
    _memory.clear()
    if client:
        try:
            client.incr("eq:version")
        except redis.RedisError:
            log.warning("Redis unavailable")

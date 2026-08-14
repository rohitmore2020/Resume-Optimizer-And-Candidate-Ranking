from redis.asyncio import Redis

from src.main import redis_client


async def get_redis() -> Redis:
    return redis_client

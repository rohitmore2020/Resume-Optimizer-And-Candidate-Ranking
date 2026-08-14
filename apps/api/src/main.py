from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from src.core.config import get_settings
from src.core.db import check_database_connection, close_database_connection

settings = get_settings()
redis_client = Redis.from_url(settings.redis_url, decode_responses=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await redis_client.aclose()
    await close_database_connection()


app = FastAPI(title="RankForge API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


async def check_redis_connection() -> bool:
    """Return whether Redis responds to PING."""
    try:
        return bool(await redis_client.ping())
    except Exception:
        return False


@app.get("/health", tags=["operations"])
async def health() -> dict[str, str]:
    """Report health based on real PostgreSQL and Redis connectivity."""
    database_connected = await check_database_connection()
    redis_connected = await check_redis_connection()
    payload = {
        "status": "ok" if database_connected and redis_connected else "unavailable",
        "db": "connected" if database_connected else "unavailable",
        "redis": "connected" if redis_connected else "unavailable",
    }
    if not database_connected or not redis_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=payload)
    return payload


from src.auth.router import router as auth_router  # noqa: E402

app.include_router(auth_router)

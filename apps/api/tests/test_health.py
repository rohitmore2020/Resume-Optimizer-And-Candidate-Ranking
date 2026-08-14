import httpx
import pytest

from src.main import app


@pytest.mark.asyncio
async def test_health_checks_postgres_and_redis() -> None:
    """Compose/CI services must be reachable; no dependency is mocked here."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok", "db": "connected", "redis": "connected"}

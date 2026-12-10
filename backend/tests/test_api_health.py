"""Integration tests for API health and basic endpoints."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


@pytest.mark.asyncio
async def test_openapi_available():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/openapi.json")
    assert response.status_code == 200
    spec = response.json()
    assert "paths" in spec
    assert "/api/v1/lemmatize" in spec["paths"]
    assert "/api/v1/evaluate" in spec["paths"]


@pytest.mark.asyncio
async def test_evaluate_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "samples": [
                {"word": "மரங்கள்", "expected_lemma": "மரம்", "pos": "NOUN"}
            ],
            "isolate_memory": True
        }
        response = await client.post("/api/v1/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_samples"] == 1
    assert "accuracy" in data
    assert "f1_score" in data

"""Backend API tests."""

from fastapi.testclient import TestClient

from backend.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "backend"


def test_crawl_fixture():
    response = client.post(
        "/crawl",
        json={"url": "fixture://sample_pages/index.html"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"]["title"] == "Sample Store Home"
    assert data["result"]["status"] == "ok"


def test_crawl_requires_url():
    response = client.post("/crawl", json={"url": "   "})
    assert response.status_code == 400

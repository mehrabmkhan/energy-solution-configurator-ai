from fastapi.testclient import TestClient

from web.main import app


def test_catalog_api_returns_fictional_products() -> None:
    client = TestClient(app)
    response = client.get("/api/catalog")

    assert response.status_code == 200
    assert any(item["name"] == "GridMeter 300" for item in response.json())


def test_dashboard_loads() -> None:
    client = TestClient(app)
    response = client.get("/")

    assert response.status_code == 200
    assert "New Application" in response.text

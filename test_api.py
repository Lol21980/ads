from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.main import app
from src.api import service


VALID = {
    "country_code": "SWE",
    "region": "Europe & Central Asia",
    "year": 2024,
    "country_name": "Sweden",
    "description": "Northern Europe country",
}


def test_health(api_env):
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["model_loaded"] is True


def test_group_stats(api_env):
    with TestClient(app) as client:
        response = client.get("/groups/Europe%20%26%20Central%20Asia/stats")
        assert response.status_code == 200
        assert response.json()["records"] == 30


def test_group_unknown(api_env):
    with TestClient(app) as client:
        assert client.get("/groups/Unknown/stats").status_code == 404


def test_top_limit(api_env):
    with TestClient(app) as client:
        response = client.get("/features/top?limit=2")
        assert response.status_code == 200
        assert len(response.json()) == 2


def test_predict_ok(api_env):
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID)
        assert response.status_code == 200
        assert isinstance(response.json()["prediction"], float)


def test_predict_invalid(api_env):
    with TestClient(app) as client:
        response = client.post("/predict", json={**VALID, "year": 1900})
        assert response.status_code == 422


def test_predict_no_model(api_env):
    with TestClient(app) as client:
        service.STATE.model = None
        response = client.post("/predict", json=VALID)
        assert response.status_code == 503

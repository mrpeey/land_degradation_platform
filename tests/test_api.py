import os

# Keep tests fast: reduce epochs during import-time model training
if "EPOCHS" not in os.environ:
    os.environ["EPOCHS"] = "1"

from src.terra_genesis.api import app


def test_soil_health_success():
    with app.test_client() as client:
        resp = client.post(
            "/api/soil-health",
            json={"moisture": 0.4, "pH": 6.8, "organic_matter": 4.1},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert "soil_health_score" in data
        assert isinstance(data["soil_health_score"], float)


def test_soil_health_missing_fields_returns_400():
    with app.test_client() as client:
        resp = client.post(
            "/api/soil-health",
            json={"moisture": 0.4, "organic_matter": 4.1},  # missing pH
        )
        assert resp.status_code == 400
        data = resp.get_json()
        assert "error" in data


def test_soil_health_non_numeric_returns_400():
    with app.test_client() as client:
        resp = client.post(
            "/api/soil-health",
            json={"moisture": 0.4, "pH": "high", "organic_matter": 4.1},
        )
        assert resp.status_code == 400
        data = resp.get_json()
        assert "error" in data


def test_health_ok():
    with app.test_client() as client:
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data.get("status") == "ok"
        assert "model_source" in data

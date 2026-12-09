from fastapi.testclient import TestClient
from backend.main import app
from backend.database import init_db

def test_health():
    init_db()
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_incident_requires_description():
    with TestClient(app) as client:
        response = client.post("/incidents", json={"description": "short"})
        assert response.status_code == 422

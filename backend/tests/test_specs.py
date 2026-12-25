from fastapi.testclient import TestClient
from app.main import app, on_startup

def test_health_and_create_spec():
    on_startup()
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    created = client.post("/api/specs", json={"title": "Auth flow", "brief": "JWT login and refresh"})
    assert created.status_code == 200
    data = created.json()
    assert data["title"] == "Auth flow"
    assert data["qa_gate_status"] == "planned_a2a"

    listed = client.get("/api/specs")
    assert listed.status_code == 200
    assert any(item["id"] == data["id"] for item in listed.json())

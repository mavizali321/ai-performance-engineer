from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_health_check() -> None:
    """Unversioned health check used by infra/orchestrator liveness probes."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

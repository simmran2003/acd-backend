
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_overview():
    response = client.get("/overview")

    assert response.status_code == 200

    data = response.json()

    assert "metrics" in data
    assert "repository_health" in data
    assert "recent_findings" in data
    assert "recent_activity" in data


def test_overview_metrics():
    response = client.get("/overview")

    metrics = response.json()["metrics"]

    assert metrics["total_repositories"] == 2
    assert metrics["repositories_added_this_month"] == 2
    assert metrics["active_scans"] == 0
    assert metrics["confirmed_bugs"] == 0
    assert metrics["fixes_merged"] == 0


def test_overview_repository_health():
    response = client.get("/overview")

    health = response.json()["repository_health"]

    assert health["healthy"] == 2
    assert health["needs_attention"] == 0
    assert health["critical"] == 0


def test_overview_recent_data_is_empty():
    response = client.get("/overview")

    data = response.json()

    assert data["recent_findings"] == []
    assert data["recent_activity"] == []

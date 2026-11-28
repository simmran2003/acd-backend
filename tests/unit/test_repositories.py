from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_repositories():
    response = client.get("/repositories")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert len(data["repositories"]) == 2


def test_repository_response_structure():
    response = client.get("/repositories")

    repository = response.json()["repositories"][0]

    assert repository["id"] == "repo-001"
    assert repository["name"] == "payment-service"
    assert repository["language"] == "Python"
    assert repository["status"] == "connected"

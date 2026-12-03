from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.infrastructure.users.memory import InMemoryUserStore
from app.main import app


def test_github_service_lifecycle(monkeypatch):
    github_service = Mock()
    oauth_service = Mock()

    github_factory = Mock(return_value=github_service)
    oauth_factory = Mock(return_value=oauth_service)

    monkeypatch.setattr(
        "app.main.GitHubIntegrationService",
        github_factory,
    )
    monkeypatch.setattr(
        "app.main.GitHubOAuthService",
        oauth_factory,
    )

    with TestClient(app):
        github_factory.assert_called_once()
        oauth_factory.assert_called_once()

        assert app.state.github_service is github_service
        assert app.state.github_oauth_service is oauth_service
        assert isinstance(app.state.user_store, InMemoryUserStore)

        github_service.close.assert_not_called()
        oauth_service.close.assert_not_called()

    github_service.close.assert_called_once()
    oauth_service.close.assert_called_once()

from unittest.mock import Mock

from app.core.config import Settings
from app.integrations.github.service import GitHubIntegrationService


def test_get_app_installations():
    service = GitHubIntegrationService(Settings())

    service.authenticator.generate_app_jwt = Mock(return_value="test-app-jwt")

    expected_installations = [
        {"id": 123, "account": {"login": "test-user"}},
    ]

    service.client.get_app_installations = Mock(return_value=expected_installations)

    result = service.get_app_installations()

    assert result == expected_installations

    service.authenticator.generate_app_jwt.assert_called_once_with()

    service.client.get_app_installations.assert_called_once_with("test-app-jwt")


def test_get_installation_repositories():
    service = GitHubIntegrationService(Settings())

    service.authenticator.generate_app_jwt = Mock(return_value="test-app-jwt")

    token_response = {
        "token": "test-installation-token",
    }

    service.client.create_installation_access_token = Mock(return_value=token_response)

    expected_repositories = [
        {"id": 101, "name": "payment-service"},
        {"id": 102, "name": "user-service"},
    ]

    service.client.get_installation_repositories = Mock(
        return_value=expected_repositories
    )

    result = service.get_installation_repositories(
        installation_id=123,
    )

    assert result == expected_repositories

    service.authenticator.generate_app_jwt.assert_called_once_with()

    service.client.create_installation_access_token.assert_called_once_with(
        installation_id=123,
        app_jwt="test-app-jwt",
    )

    service.client.get_installation_repositories.assert_called_once_with(
        installation_token="test-installation-token",
    )

    service.close()

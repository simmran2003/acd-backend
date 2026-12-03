from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

from app.core.config import Settings
from app.integrations.github.oauth.service import GitHubOAuthService


def test_authenticate_user():
    settings = Settings(
        github_client_id="test-client-id",
        github_client_secret="test-client-secret",
        github_oauth_callback_url="https://example.com/auth/github/callback",
    )

    service = GitHubOAuthService(settings)

    service.client.exchange_code_for_token = Mock(
        return_value={
            "access_token": "test-access-token",
            "token_type": "bearer",
        }
    )

    service.client.get_authenticated_user = Mock(
        return_value={
            "id": 12345678,
            "login": "test-user",
            "name": "Test User",
            "avatar_url": "https://example.com/avatar.png",
            "email": "test@example.com",
        }
    )

    result = service.authenticate_user("test-auth-code")

    assert result == {
        "github_user_id": 12345678,
        "github_username": "test-user",
        "name": "Test User",
        "avatar_url": "https://example.com/avatar.png",
    }

    service.client.exchange_code_for_token.assert_called_once_with("test-auth-code")

    service.client.get_authenticated_user.assert_called_once_with("test-access-token")


def test_close_closes_oauth_client():
    settings = Settings(
        github_client_id="test-client-id",
        github_client_secret="test-client-secret",
        github_oauth_callback_url="https://example.com/auth/github/callback",
    )

    service = GitHubOAuthService(settings)
    service.client.close = Mock()

    service.close()

    service.client.close.assert_called_once()


def test_create_authorization_request():
    settings = Settings(
        github_client_id="test-client-id",
        github_client_secret="test-client-secret",
        github_oauth_callback_url=("https://example.com/auth/github/callback"),
    )

    service = GitHubOAuthService(settings)

    authorization_url, state = service.create_authorization_request()

    parsed_url = urlsplit(authorization_url)
    params = parse_qs(parsed_url.query)

    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "github.com"
    assert parsed_url.path == "/login/oauth/authorize"

    assert params["client_id"] == ["test-client-id"]
    assert params["redirect_uri"] == ["https://example.com/auth/github/callback"]
    assert params["state"] == [state]
    assert len(state) >= 32


def test_validate_state_with_matching_values():
    service = GitHubOAuthService(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    assert service.validate_state(
        "random-state-value",
        "random-state-value",
    )

    service.close()


def test_validate_state_with_mismatched_values():
    service = GitHubOAuthService(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    assert not service.validate_state(
        "expected-state",
        "different-state",
    )

    service.close()


def test_validate_state_with_empty_values():
    service = GitHubOAuthService(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    assert not service.validate_state("", "received-state")
    assert not service.validate_state("expected-state", "")

    service.close()

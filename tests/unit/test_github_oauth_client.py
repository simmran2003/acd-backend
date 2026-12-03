from unittest.mock import Mock

import httpx
import pytest

from app.core.config import Settings
from app.integrations.github.oauth.client import GitHubOAuthClient


def test_exchange_code_for_token():
    settings = Settings(
        github_client_id="test-client-id",
        github_client_secret="test-client-secret",
        github_oauth_callback_url=("https://example.com/auth/github/callback"),
    )

    client = GitHubOAuthClient(settings)

    expected_response = {
        "access_token": "test-access-token",
        "token_type": "bearer",
        "scope": "read:user",
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_response

    client.client.post = Mock(return_value=mock_response)

    result = client.exchange_code_for_token("test-auth-code")

    assert result == expected_response

    client.client.post.assert_called_once_with(
        client.TOKEN_URL,
        data={
            "client_id": "test-client-id",
            "client_secret": "test-client-secret",
            "code": "test-auth-code",
            "redirect_uri": "https://example.com/auth/github/callback",
        },
    )


def test_exchange_code_for_token_raises_on_oauth_error():
    client = GitHubOAuthClient(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    mock_response = Mock()
    mock_response.json.return_value = {
        "error": "bad_verification_code",
        "error_description": "The code has expired.",
    }

    client.client.post = Mock(return_value=mock_response)

    with pytest.raises(
        ValueError,
        match="bad_verification_code",
    ):
        client.exchange_code_for_token("expired-code")


def test_get_authenticated_user():
    client = GitHubOAuthClient(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    expected_user = {
        "id": 12345678,
        "login": "test-user",
        "name": "Test User",
        "avatar_url": "https://example.com/avatar.png",
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_user

    client.client.get = Mock(return_value=mock_response)

    result = client.get_authenticated_user(
        access_token="test-access-token",
    )

    assert result == expected_user

    client.client.get.assert_called_once_with(
        "https://api.github.com/user",
        headers={
            "Authorization": "Bearer test-access-token",
        },
    )


def test_get_authenticated_user_raises_on_http_error():
    client = GitHubOAuthClient(
        Settings(
            github_client_id="test-client-id",
            github_client_secret="test-client-secret",
        )
    )

    request = httpx.Request(
        "GET",
        "https://api.github.com/user",
    )
    response = httpx.Response(
        401,
        request=request,
    )

    client.client.get = Mock(
        side_effect=httpx.HTTPStatusError(
            "Unauthorized",
            request=request,
            response=response,
        )
    )

    with pytest.raises(httpx.HTTPStatusError):
        client.get_authenticated_user(
            access_token="invalid-token",
        )

    client.close()

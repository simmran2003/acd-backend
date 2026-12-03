from unittest.mock import Mock

import httpx
import pytest

from app.integrations.github.client import GitHubAPIClient


def test_create_installation_access_token():
    client = GitHubAPIClient()

    expected_response = {
        "token": "test-installation-token",
        "expires_at": "2026-12-01T22:00:00Z",
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_response

    client.client.post = Mock(return_value=mock_response)

    result = client.create_installation_access_token(
        installation_id=12345,
        app_jwt="test-app-jwt",
    )

    assert result == expected_response

    client.client.post.assert_called_once_with(
        "/app/installations/12345/access_tokens",
        headers={"Authorization": "Bearer test-app-jwt"},
    )

    client.close()


def test_create_installation_access_token_raises_on_api_error():
    client = GitHubAPIClient()

    request = httpx.Request(
        "POST",
        "https://api.github.com/app/installations/12345/access_tokens",
    )

    response = httpx.Response(
        401,
        request=request,
        json={"message": "Bad credentials"},
    )

    client.client.post = Mock(
        return_value=response,
    )

    with pytest.raises(httpx.HTTPStatusError):
        client.create_installation_access_token(
            installation_id=12345,
            app_jwt="invalid-app-jwt",
        )


def test_get_app_installations():
    client = GitHubAPIClient()

    expected_response = [
        {
            "id": 12345,
            "account": {
                "login": "test-user",
                "type": "User",
            },
        }
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_response
    mock_response.links = {}

    client.client.get = Mock(return_value=mock_response)

    result = client.get_app_installations(
        app_jwt="test-app-jwt",
    )

    assert result == expected_response

    client.client.get.assert_called_once_with(
        "/app/installations",
        headers={"Authorization": "Bearer test-app-jwt"},
        params={"per_page": 100},
    )


def test_get_app_installations_with_multiple_pages():
    client = GitHubAPIClient()

    first_page = [
        {"id": 12345, "account": {"login": "user-one"}},
    ]

    second_page = [
        {"id": 67890, "account": {"login": "user-two"}},
    ]

    first_response = Mock()
    first_response.json.return_value = first_page
    first_response.links = {
        "next": {"url": "https://api.github.com/app/installations?per_page=100&page=2"}
    }

    second_response = Mock()
    second_response.json.return_value = second_page
    second_response.links = {}

    client.client.get = Mock(
        side_effect=[first_response, second_response],
    )

    result = client.get_app_installations(
        app_jwt="test-app-jwt",
    )

    assert result == first_page + second_page
    assert client.client.get.call_count == 2


def test_get_app_installations_rejects_untrusted_pagination_url():
    client = GitHubAPIClient()

    mock_response = Mock()
    mock_response.json.return_value = [{"id": 12345}]
    mock_response.links = {
        "next": {
            "url": "https://example.com/steal-token",
        }
    }

    client.client.get = Mock(return_value=mock_response)

    with pytest.raises(ValueError, match="unexpected pagination URL"):
        client.get_app_installations(
            app_jwt="test-app-jwt",
        )

    assert client.client.get.call_count == 1


def test_get_installation_repositories():
    client = GitHubAPIClient()

    expected_repositories = [
        {
            "id": 101,
            "name": "payment-service",
            "full_name": "test-user/payment-service",
            "private": True,
        },
        {
            "id": 102,
            "name": "user-service",
            "full_name": "test-user/user-service",
            "private": True,
        },
    ]

    mock_response = Mock()
    mock_response.json.return_value = {
        "total_count": 2,
        "repositories": expected_repositories,
    }
    mock_response.links = {}

    client.client.get = Mock(return_value=mock_response)

    result = client.get_installation_repositories(
        installation_token="test-installation-token",
    )

    assert result == expected_repositories

    client.client.get.assert_called_once_with(
        "/installation/repositories",
        headers={
            "Authorization": "Bearer test-installation-token",
        },
        params={"per_page": 100},
    )


def test_get_installation_repositories_with_multiple_pages():
    client = GitHubAPIClient()

    first_page = Mock()
    first_page.json.return_value = {
        "total_count": 2,
        "repositories": [
            {"id": 101, "name": "payment-service"},
        ],
    }
    first_page.links = {
        "next": {
            "url": (
                "https://api.github.com/installation/repositories?per_page=100&page=2"
            )
        }
    }

    second_page = Mock()
    second_page.json.return_value = {
        "total_count": 2,
        "repositories": [
            {"id": 102, "name": "user-service"},
        ],
    }
    second_page.links = {}

    client.client.get = Mock(side_effect=[first_page, second_page])

    result = client.get_installation_repositories(
        installation_token="test-installation-token",
    )

    assert result == [
        {"id": 101, "name": "payment-service"},
        {"id": 102, "name": "user-service"},
    ]

    assert client.client.get.call_count == 2


def test_get_installation_repositories_rejects_untrusted_pagination_url():
    client = GitHubAPIClient()

    mock_response = Mock()
    mock_response.json.return_value = {
        "total_count": 1,
        "repositories": [
            {"id": 101, "name": "payment-service"},
        ],
    }
    mock_response.links = {
        "next": {
            "url": "https://example.com/steal-token",
        }
    }

    client.client.get = Mock(return_value=mock_response)

    with pytest.raises(
        ValueError,
        match="unexpected pagination URL",
    ):
        client.get_installation_repositories(
            installation_token="test-installation-token",
        )

    assert client.client.get.call_count == 1


def test_get_installation_repositories_raises_on_api_error():
    client = GitHubAPIClient()

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
        "GitHub API returned 403",
        request=Mock(),
        response=Mock(),
    )

    client.client.get = Mock(return_value=mock_response)

    with pytest.raises(httpx.HTTPStatusError):
        client.get_installation_repositories(
            installation_token="test-installation-token",
        )

    client.close()

from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import app


def test_github_callback_creates_user():
    with TestClient(app) as client:
        oauth_service = app.state.github_oauth_service

        oauth_service.validate_state = Mock(return_value=True)
        oauth_service.authenticate_user = Mock(
            return_value={
                "github_user_id": 12345,
                "github_username": "developer123",
                "name": "Developer",
                "avatar_url": "https://example.com/avatar.png",
            }
        )

        response = client.get(
            "/auth/github/callback",
            params={
                "code": "test-code",
                "state": "test-state",
            },
            cookies={
                "github_oauth_state": "test-state",
            },
            follow_redirects=False,
        )

        assert response.status_code == 303
        assert response.headers["location"] == (
            app.state.settings.frontend_url.rstrip("/")
        )

        oauth_service.authenticate_user.assert_called_once_with(
            "test-code"
        )

        user = app.state.user_store.get_by_github_id(12345)
        assert user is not None
        assert user.github_username == "developer123"

        cookie = response.headers.get("set-cookie", "")
        assert "github_oauth_state=" in cookie
        assert "max-age=0" in cookie.lower()


def test_github_callback_rejects_missing_parameters():
    with TestClient(app) as client:
        oauth_service = app.state.github_oauth_service
        oauth_service.authenticate_user = Mock()

        response = client.get(
            "/auth/github/callback",
            params={"code": "test-code"},
            follow_redirects=False,
        )

        assert response.status_code == 303
        assert "auth_error=invalid_oauth_request" in (
            response.headers["location"]
        )

        oauth_service.authenticate_user.assert_not_called()


def test_github_callback_handles_authorization_denial():
    with TestClient(app) as client:
        oauth_service = app.state.github_oauth_service
        oauth_service.authenticate_user = Mock()

        response = client.get(
            "/auth/github/callback",
            params={"error": "access_denied"},
            cookies={"github_oauth_state": "test-state"},
            follow_redirects=False,
        )

        assert response.status_code == 303
        assert "auth_error=github_authorization_denied" in (
            response.headers["location"]
        )

        oauth_service.authenticate_user.assert_not_called()


import secrets
from urllib.parse import urlencode

from app.core.config import Settings
from app.integrations.github.oauth.client import GitHubOAuthClient


class GitHubOAuthService:
    def __init__(self, settings: Settings) -> None:
        self.client = GitHubOAuthClient(settings)

    def authenticate_user(self, code: str) -> dict:
        token_response = self.client.exchange_code_for_token(code)
        access_token = token_response["access_token"]
        user = self.client.get_authenticated_user(access_token)

        if not user.get("id") or not user.get("login"):
            raise ValueError(
                "GitHub user profile is missing required fields."
            )

        return {
            "github_user_id": user["id"],
            "github_username": user["login"],
            "name": user.get("name"),
            "avatar_url": user.get("avatar_url"),
        }

    def create_authorization_request(self) -> tuple[str, str]:
        state = secrets.token_urlsafe(32)

        params = {
            "client_id": self.client.client_id,
            "redirect_uri": self.client.redirect_uri,
            "state": state,
        }

        authorization_url = (
            "https://github.com/login/oauth/authorize?"
            + urlencode(params)
        )

        return authorization_url, state

    def validate_state(
        self,
        expected_state: str,
        received_state: str,
    ) -> bool:
        if not expected_state or not received_state:
            return False

        return secrets.compare_digest(
            expected_state,
            received_state,
        )

    def close(self) -> None:
        self.client.close()


import httpx

from app.core.config import Settings


class GitHubOAuthClient:
    TOKEN_URL = "https://github.com/login/oauth/access_token"
    USER_URL = "https://api.github.com/user"

    def __init__(self, settings: Settings) -> None:
        self.client_id = settings.github_client_id
        self.redirect_uri = settings.github_oauth_callback_url

        self.client = httpx.Client(
            headers={
                "Accept": "application/json",
                "User-Agent": "AI-Code-Detective",
            },
            timeout=10.0,
        )

        self.client_secret = settings.github_client_secret

    def exchange_code_for_token(self, code: str) -> dict:
        response = self.client.post(
            self.TOKEN_URL,
            data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "code": code,
                "redirect_uri": self.redirect_uri,
            },
        )

        token_response = response.json()

        if "error" in token_response:
            raise ValueError(token_response["error"])

        return token_response

    def get_authenticated_user(self, access_token: str) -> dict:
        response = self.client.get(
            self.USER_URL,
            headers={
                "Authorization": f"Bearer {access_token}",
            },
        )

        response.raise_for_status()
        return response.json()

    def close(self) -> None:
        self.client.close()

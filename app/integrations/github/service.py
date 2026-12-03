from app.core.config import Settings
from app.integrations.github.auth import GitHubAppAuthenticator
from app.integrations.github.client import GitHubAPIClient


class GitHubIntegrationService:
    def __init__(self, settings: Settings) -> None:
        self.authenticator = GitHubAppAuthenticator(settings)
        self.client = GitHubAPIClient()

    def get_app_installations(self) -> list[dict]:
        app_jwt = self.authenticator.generate_app_jwt()

        return self.client.get_app_installations(app_jwt)

    def get_installation_repositories(
        self,
        installation_id: int,
    ) -> list[dict]:
        app_jwt = self.authenticator.generate_app_jwt()

        token_response = self.client.create_installation_access_token(
            installation_id=installation_id,
            app_jwt=app_jwt,
        )

        installation_token = token_response.get("token")

        if not installation_token:
            raise ValueError(
                "GitHub installation token response did not contain a token."
            )

        return self.client.get_installation_repositories(
            installation_token=installation_token,
        )

    def close(self) -> None:
        self.client.close()

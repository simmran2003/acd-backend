from urllib.parse import urlsplit

import httpx


class GitHubAPIClient:
    BASE_URL = "https://api.github.com"
    API_VERSION = "2026-03-10"

    def __init__(self) -> None:
        self.client = httpx.Client(
            base_url=self.BASE_URL,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": self.API_VERSION,
                "User-Agent": "AI-Code-Detective",
            },
            timeout=10.0,
        )

    def create_installation_access_token(
        self,
        installation_id: int,
        app_jwt: str,
    ) -> dict:
        response = self.client.post(
            f"/app/installations/{installation_id}/access_tokens",
            headers={
                "Authorization": f"Bearer {app_jwt}",
            },
        )

        response.raise_for_status()
        return response.json()

    def get_app_installations(self, app_jwt: str) -> list[dict]:
        installations = []
        next_url = "/app/installations"
        params = {"per_page": 100}

        headers = {
            "Authorization": f"Bearer {app_jwt}",
        }

        while next_url:
            response = self.client.get(
                next_url,
                headers=headers,
                params=params,
            )

            response.raise_for_status()

            installations.extend(response.json())

            next_url = response.links.get("next", {}).get("url")

            if next_url:
                parsed_url = urlsplit(next_url)

                if (
                    parsed_url.scheme != "https"
                    or parsed_url.hostname != "api.github.com"
                ):
                    raise ValueError("GitHub returned an unexpected pagination URL.")

            # Only send per_page on the initial request.
            params = None

        return installations

    def get_installation_repositories(
        self,
        installation_token: str,
    ) -> list[dict]:
        repositories = []
        next_url = "/installation/repositories"
        params = {"per_page": 100}

        headers = {
            "Authorization": f"Bearer {installation_token}",
        }

        while next_url:
            response = self.client.get(
                next_url,
                headers=headers,
                params=params,
            )

            response.raise_for_status()

            repositories.extend(response.json().get("repositories", []))

            next_url = response.links.get("next", {}).get("url")

            if next_url:
                parsed_url = urlsplit(next_url)

                if (
                    parsed_url.scheme != "https"
                    or parsed_url.hostname != "api.github.com"
                ):
                    raise ValueError("GitHub returned an unexpected pagination URL.")

            params = None

        return repositories

    def close(self) -> None:
        self.client.close()

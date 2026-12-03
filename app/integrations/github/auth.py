
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt

from app.core.config import Settings


class GitHubAppAuthenticator:
    def __init__(self, settings: Settings) -> None:
        self.app_id = settings.github_app_id
        self.private_key_path = Path(settings.github_private_key_path)

    def generate_app_jwt(self) -> str:
        if not self.app_id:
            raise ValueError("GitHub App ID is not configured.")

        if not self.private_key_path.is_file():
            raise FileNotFoundError(
                "GitHub App private key file not found."
            )

        private_key = self.private_key_path.read_text(
            encoding="utf-8"
        )

        now = datetime.now(UTC)

        payload = {
            "iat": int((now - timedelta(seconds=60)).timestamp()),
            "exp": int((now + timedelta(minutes=9)).timestamp()),
            "iss": self.app_id,
        }

        return jwt.encode(
            payload,
            private_key,
            algorithm="RS256",
        )

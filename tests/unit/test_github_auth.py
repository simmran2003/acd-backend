import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.core.config import Settings
from app.integrations.github.auth import GitHubAppAuthenticator


@pytest.fixture
def github_authenticator(tmp_path):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    private_key_path = tmp_path / "test-private-key.pem"

    private_key_path.write_bytes(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )

    settings = Settings(
        github_app_id="12345",
        github_private_key_path=str(private_key_path),
    )

    return GitHubAppAuthenticator(settings), private_key


def test_generate_app_jwt(github_authenticator):
    authenticator, private_key = github_authenticator

    token = authenticator.generate_app_jwt()

    public_key = private_key.public_key()

    decoded = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        issuer="12345",
    )

    assert decoded["iss"] == "12345"
    assert "iat" in decoded
    assert "exp" in decoded


def test_generate_app_jwt_without_app_id(tmp_path):
    settings = Settings(
        github_app_id="",
        github_private_key_path=str(tmp_path / "key.pem"),
    )

    authenticator = GitHubAppAuthenticator(settings)

    with pytest.raises(ValueError, match="GitHub App ID"):
        authenticator.generate_app_jwt()


def test_generate_app_jwt_with_missing_key():
    settings = Settings(
        github_app_id="12345",
        github_private_key_path="/nonexistent/private-key.pem",
    )

    authenticator = GitHubAppAuthenticator(settings)

    with pytest.raises(FileNotFoundError):
        authenticator.generate_app_jwt()

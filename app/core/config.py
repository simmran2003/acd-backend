from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Code Detective"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    frontend_url: str = "http://127.0.0.1:5173"

    aws_region: str = "ap-south-1"
    dynamodb_table_name: str = "acd-platform-data"
    s3_bucket_name: str = ""

    openai_api_key: str = ""

    # GitHub App configuration
    github_app_id: str = ""
    github_private_key_path: str = ""

    # GitHub OAuth configuration
    github_client_id: str = ""
    github_client_secret: str = ""
    github_oauth_callback_url: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

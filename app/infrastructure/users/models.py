
from datetime import UTC, datetime

from pydantic import BaseModel, Field


class User(BaseModel):
    user_id: str
    github_user_id: int
    github_username: str
    name: str | None = None
    avatar_url: str | None = None
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

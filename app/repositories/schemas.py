from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RepositoryResponse(BaseModel):
    id: str
    name: str
    full_name: str
    description: str | None = None
    language: str | None = None
    default_branch: str = "main"
    status: Literal["connected", "disconnected"] = "connected"
    created_at: datetime


class RepositoryListResponse(BaseModel):
    repositories: list[RepositoryResponse]
    total: int = Field(ge=0)


from datetime import datetime

from pydantic import BaseModel, Field


class OverviewMetrics(BaseModel):
    total_repositories: int = Field(ge=0)
    repositories_added_this_month: int = Field(ge=0)
    active_scans: int = Field(ge=0)
    confirmed_bugs: int = Field(ge=0)
    fixes_merged: int = Field(ge=0)


class RepositoryHealth(BaseModel):
    healthy: int = Field(ge=0)
    needs_attention: int = Field(ge=0)
    critical: int = Field(ge=0)


class RecentFinding(BaseModel):
    id: str
    title: str
    repository: str
    description: str
    severity: str
    status: str
    detected_at: datetime


class RecentActivity(BaseModel):
    id: str
    event_type: str
    description: str
    repository: str
    occurred_at: datetime


class OverviewResponse(BaseModel):
    metrics: OverviewMetrics
    repository_health: RepositoryHealth
    recent_findings: list[RecentFinding]
    recent_activity: list[RecentActivity]

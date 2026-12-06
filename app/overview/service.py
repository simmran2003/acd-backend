from datetime import UTC, datetime

from app.overview.schemas import (
    OverviewMetrics,
    OverviewResponse,
    RepositoryHealth,
)
from app.repositories.repository import RepositoryDataAccess


class OverviewService:
    def __init__(self, repository_data_access: RepositoryDataAccess) -> None:
        self.repository_data_access = repository_data_access

    def get_overview(self) -> OverviewResponse:
        repositories = self.repository_data_access.get_all()
        now = datetime.now(UTC)

        repositories_added_this_month = sum(
            1
            for repository in repositories
            if repository.created_at.year == now.year
            and repository.created_at.month == now.month
        )

        return OverviewResponse(
            metrics=OverviewMetrics(
                total_repositories=len(repositories),
                repositories_added_this_month=repositories_added_this_month,
                active_scans=0,
                confirmed_bugs=0,
                fixes_merged=0,
            ),
            repository_health=RepositoryHealth(
                healthy=len(repositories),
                needs_attention=0,
                critical=0,
            ),
            recent_findings=[],
            recent_activity=[],
        )

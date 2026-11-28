from app.repositories.repository import RepositoryDataAccess
from app.repositories.schemas import RepositoryListResponse


class RepositoryService:
    def __init__(self, data_access: RepositoryDataAccess) -> None:
        self.data_access = data_access

    def get_repositories(self) -> RepositoryListResponse:
        repositories = self.data_access.get_all()

        return RepositoryListResponse(
            repositories=repositories,
            total=len(repositories),
        )

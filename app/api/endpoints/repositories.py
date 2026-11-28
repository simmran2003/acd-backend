from fastapi import FastAPI

from app.repositories.repository import RepositoryDataAccess
from app.repositories.schemas import RepositoryListResponse
from app.repositories.service import RepositoryService


def register_repository_endpoints(app: FastAPI) -> None:
    data_access = RepositoryDataAccess()
    service = RepositoryService(data_access)

    @app.get(
        "/repositories",
        response_model=RepositoryListResponse,
        tags=["Repositories"],
    )
    async def list_repositories() -> RepositoryListResponse:
        return service.get_repositories()

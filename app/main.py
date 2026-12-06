import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.endpoints.auth import register_auth_endpoints
from app.api.endpoints.health import register_health_endpoints
from app.api.endpoints.repositories import register_repository_endpoints
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.logging import setup_logging
from app.infrastructure.users.memory import InMemoryUserStore
from app.integrations.github.oauth.service import GitHubOAuthService
from app.integrations.github.service import GitHubIntegrationService
from app.overview.schemas import OverviewResponse
from app.overview.service import OverviewService
from app.repositories.repository import RepositoryDataAccess
from app.users.service import UserService

setup_logging()

settings = get_settings()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.settings = settings
    github_service = GitHubIntegrationService(settings)
    oauth_service = GitHubOAuthService(settings)

    app.state.github_service = github_service
    app.state.github_oauth_service = oauth_service

    user_store = InMemoryUserStore()
    app.state.user_store = user_store

    user_service = UserService(user_store)
    app.state.user_service = user_service

    logger.info("Application services initialized")

    yield

    oauth_service.close()
    github_service.close()

    logger.info("Application services closed")


app = FastAPI(
    title=settings.app_name,
    description="AI-powered code investigation and bug patching platform.",
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url.rstrip("/"),
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def handle_app_exception(
    request: Request,
    exc: AppException,
):
    logger.warning(
        "Application error: %s | Path: %s",
        exc.message,
        request.url.path,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(Exception)
async def handle_unexpected_exception(
    request: Request,
    exc: Exception,
):
    logger.exception(
        "Unexpected error | Path: %s",
        request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
        },
    )


repository_data_access = RepositoryDataAccess()
overview_service = OverviewService(repository_data_access)


@app.get(
    "/overview",
    response_model=OverviewResponse,
    tags=["Overview"],
)
def get_overview() -> OverviewResponse:
    return overview_service.get_overview()


register_health_endpoints(app)
register_repository_endpoints(app)
register_auth_endpoints(app)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

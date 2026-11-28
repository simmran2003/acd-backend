from datetime import UTC, datetime

from app.repositories.schemas import RepositoryResponse


class RepositoryDataAccess:
    def __init__(self) -> None:
        self._repositories = [
            RepositoryResponse(
                id="repo-001",
                name="payment-service",
                full_name="simmran2003/payment-service",
                description="Payment processing service",
                language="Python",
                default_branch="main",
                status="connected",
                created_at=datetime.now(UTC),
            ),
            RepositoryResponse(
                id="repo-002",
                name="user-service",
                full_name="simmran2003/user-service",
                description="User management service",
                language="Java",
                default_branch="main",
                status="connected",
                created_at=datetime.now(UTC),
            ),
        ]

    def get_all(self) -> list[RepositoryResponse]:
        return self._repositories.copy()

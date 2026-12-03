
from datetime import UTC, datetime
from uuid import uuid4

from app.infrastructure.users.models import User
from app.infrastructure.users.store import UserStore


class UserService:
    def __init__(self, user_store: UserStore) -> None:
        self.user_store = user_store

    def get_or_create_from_github(self, github_user: dict) -> User:
        github_user_id = github_user["github_user_id"]

        existing_user = self.user_store.get_by_github_id(
            github_user_id
        )

        if existing_user:
            updated_user = existing_user.model_copy(
                update={
                    "github_username": github_user["github_username"],
                    "name": github_user.get("name"),
                    "avatar_url": github_user.get("avatar_url"),
                    "updated_at": datetime.now(UTC),
                }
            )

            self.user_store.update(updated_user)
            return updated_user

        user = User(
            user_id=str(uuid4()),
            github_user_id=github_user_id,
            github_username=github_user["github_username"],
            name=github_user.get("name"),
            avatar_url=github_user.get("avatar_url"),
        )

        self.user_store.create(user)
        return user

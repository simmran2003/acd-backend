from app.infrastructure.users.models import User
from app.infrastructure.users.store import UserStore


class InMemoryUserStore(UserStore):
    def __init__(self) -> None:
        self._users: dict[int, User] = {}

    def get_by_github_id(self, github_user_id: int) -> User | None:
        return self._users.get(github_user_id)

    def get_by_user_id(self, user_id: str) -> User | None:
        return next(
            (
                user
                for user in self._users.values()
                if user.user_id == user_id
            ),
            None,
        )

    def create(self, user: User) -> None:
        if user.github_user_id in self._users:
            raise ValueError("User with this GitHub ID already exists.")

        self._users[user.github_user_id] = user

    def update(self, user: User) -> None:
        if user.github_user_id not in self._users:
            raise ValueError("User does not exist.")

        self._users[user.github_user_id] = user

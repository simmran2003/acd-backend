from abc import ABC, abstractmethod

from app.infrastructure.users.models import User


class UserStore(ABC):
    @abstractmethod
    def get_by_github_id(self, github_user_id: int) -> User | None:
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: str) -> User | None:
        pass

    @abstractmethod
    def create(self, user: User) -> None:
        pass

    @abstractmethod
    def update(self, user: User) -> None:
        pass

import pytest

from app.infrastructure.users.memory import InMemoryUserStore
from app.infrastructure.users.models import User


def create_user() -> User:
    return User(
        user_id="user-123",
        github_user_id=12345,
        github_username="developer123",
        name="Developer",
        avatar_url="https://example.com/avatar.png",
    )


def test_create_and_get_user():
    store = InMemoryUserStore()
    user = create_user()

    store.create(user)

    assert store.get_by_github_id(12345) == user


def test_get_nonexistent_user_returns_none():
    store = InMemoryUserStore()

    assert store.get_by_github_id(99999) is None


def test_create_duplicate_github_user_raises_error():
    store = InMemoryUserStore()
    user = create_user()

    store.create(user)

    with pytest.raises(ValueError, match="already exists"):
        store.create(user)


def test_update_user():
    store = InMemoryUserStore()
    user = create_user()
    store.create(user)

    updated_user = user.model_copy(
        update={
            "github_username": "new-developer",
            "name": "Updated Developer",
        }
    )

    store.update(updated_user)

    assert store.get_by_github_id(12345) == updated_user


def test_update_nonexistent_user_raises_error():
    store = InMemoryUserStore()

    with pytest.raises(ValueError, match="does not exist"):
        store.update(create_user())


def test_get_user_by_internal_id():
    store = InMemoryUserStore()
    user = create_user()

    store.create(user)

    assert store.get_by_user_id("user-123") == user


def test_get_nonexistent_user_by_internal_id_returns_none():
    store = InMemoryUserStore()

    assert store.get_by_user_id("unknown-user") is None

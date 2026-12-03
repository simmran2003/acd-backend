

from app.infrastructure.users.memory import InMemoryUserStore
from app.users.service import UserService


def test_get_or_create_creates_new_user():
    store = InMemoryUserStore()
    service = UserService(store)

    github_user = {
        "github_user_id": 12345,
        "github_username": "developer123",
        "name": "Developer",
        "avatar_url": "https://example.com/avatar.png",
    }

    user = service.get_or_create_from_github(github_user)

    assert user.github_user_id == 12345
    assert user.github_username == "developer123"
    assert user.name == "Developer"
    assert user.user_id
    assert store.get_by_github_id(12345) == user


def test_get_or_create_updates_existing_user():
    store = InMemoryUserStore()
    service = UserService(store)

    github_user = {
        "github_user_id": 12345,
        "github_username": "developer123",
        "name": "Developer",
        "avatar_url": "https://example.com/avatar.png",
    }

    original_user = service.get_or_create_from_github(github_user)

    updated_github_user = {
        "github_user_id": 12345,
        "github_username": "new-developer",
        "name": "Updated Developer",
        "avatar_url": "https://example.com/new-avatar.png",
    }

    updated_user = service.get_or_create_from_github(
        updated_github_user
    )

    assert updated_user.user_id == original_user.user_id
    assert updated_user.created_at == original_user.created_at
    assert updated_user.github_username == "new-developer"
    assert updated_user.name == "Updated Developer"
    assert updated_user.avatar_url == (
        "https://example.com/new-avatar.png"
    )
    assert updated_user.updated_at >= original_user.updated_at


def test_get_or_create_handles_missing_optional_profile_fields():
    store = InMemoryUserStore()
    service = UserService(store)

    github_user = {
        "github_user_id": 12345,
        "github_username": "developer123",
    }

    user = service.get_or_create_from_github(github_user)

    assert user.name is None
    assert user.avatar_url is None


def test_get_or_create_returns_same_user_on_repeated_login():
    store = InMemoryUserStore()
    service = UserService(store)

    github_user = {
        "github_user_id": 12345,
        "github_username": "developer123",
    }

    first_user = service.get_or_create_from_github(github_user)
    second_user = service.get_or_create_from_github(github_user)

    assert first_user.user_id == second_user.user_id
    assert store.get_by_github_id(12345) == second_user

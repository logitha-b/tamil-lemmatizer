"""Unit tests for AuthService."""
import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock
from app.services.auth_service import AuthService
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import hash_password


def make_user(username="testuser", role="user", active=True):
    user = MagicMock()
    user.id = uuid.uuid4()
    user.username = username
    user.email = f"{username}@test.com"
    user.hashed_password = hash_password("ValidPass123!")
    user.role = role
    user.is_active = active
    return user


def make_repo(existing_user=None):
    repo = MagicMock()
    repo.get_by_username = AsyncMock(return_value=existing_user)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock(side_effect=lambda u: u)
    return repo


@pytest.mark.asyncio
async def test_register_new_user():
    repo = make_repo(existing_user=None)
    service = AuthService(repo)
    req = RegisterRequest(
        username="newuser",
        email="new@test.com",
        password="ValidPass123!",
    )
    result = await service.register(req)
    assert result.username == "newuser"
    repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_register_duplicate_username_raises():
    existing = make_user("alice")
    repo = make_repo(existing_user=existing)
    service = AuthService(repo)
    req = RegisterRequest(
        username="alice",
        email="alice2@test.com",
        password="ValidPass123!",
    )
    with pytest.raises(ValueError, match="already taken"):
        await service.register(req)


@pytest.mark.asyncio
async def test_login_valid_credentials():
    user = make_user("alice")
    repo = make_repo(existing_user=user)
    service = AuthService(repo)
    req = LoginRequest(username="alice", password="ValidPass123!")
    tokens = await service.login(req)
    assert tokens.access_token
    assert tokens.refresh_token
    assert tokens.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password_raises():
    user = make_user("alice")
    repo = make_repo(existing_user=user)
    service = AuthService(repo)
    req = LoginRequest(username="alice", password="WrongPassword!")
    with pytest.raises(ValueError, match="Invalid credentials"):
        await service.login(req)


@pytest.mark.asyncio
async def test_login_nonexistent_user_raises():
    repo = make_repo(existing_user=None)
    service = AuthService(repo)
    req = LoginRequest(username="ghost", password="SomePass123!")
    with pytest.raises(ValueError, match="Invalid credentials"):
        await service.login(req)


@pytest.mark.asyncio
async def test_login_inactive_user_raises():
    user = make_user("inactive", active=False)
    repo = make_repo(existing_user=user)
    service = AuthService(repo)
    req = LoginRequest(username="inactive", password="ValidPass123!")
    with pytest.raises(ValueError, match="disabled"):
        await service.login(req)

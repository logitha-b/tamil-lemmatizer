"""Authentication service - registration, login, token management."""
from __future__ import annotations
import uuid
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserRead
from app.core.logging import get_logger

logger = get_logger(__name__)


class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self._repo = user_repository

    async def register(self, request: RegisterRequest) -> UserRead:
        existing = await self._repo.get_by_username(request.username)
        if existing:
            raise ValueError(f"Username '{request.username}' already taken.")
        existing_email = await self._repo.get_by_email(request.email)
        if existing_email:
            raise ValueError(f"Email '{request.email}' already registered.")

        user = User(
            id=uuid.uuid4(),
            username=request.username,
            email=str(request.email),
            hashed_password=hash_password(request.password),
            role=request.role,
            is_active=True,
        )
        created = await self._repo.create(user)
        logger.info("user_registered", username=request.username, role=request.role)
        return UserRead.model_validate(created)

    async def login(self, request: LoginRequest) -> TokenResponse:
        user = await self._repo.get_by_username(request.username)
        if not user or not verify_password(request.password, user.hashed_password):
            raise ValueError("Invalid credentials.")
        if not user.is_active:
            raise ValueError("Account is disabled.")

        access = create_access_token(str(user.id), extra={"role": user.role})
        refresh = create_refresh_token(str(user.id))
        logger.info("user_login", username=request.username)
        return TokenResponse(access_token=access, refresh_token=refresh)

    async def get_user_by_id(self, user_id: str) -> UserRead | None:
        import uuid
        user = await self._repo.get_by_id(uuid.UUID(user_id))
        if not user:
            return None
        return UserRead.model_validate(user)

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    InvalidTokenError,
    TokenType,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPair
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._users = UserRepository(session)

    async def register(self, data: UserCreate) -> User:
        existing = await self._users.get_by_email(data.email)
        if existing is not None:
            raise ConflictError("An account with this email already exists")

        user = await self._users.create(
            email=data.email,
            password_hash=hash_password(data.password),
            full_name=data.full_name,
        )
        await self._session.commit()
        return user

    async def authenticate(self, *, email: str, password: str) -> TokenPair:
        user = await self._users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is disabled")

        return TokenPair(
            access_token=create_token(user.id, TokenType.ACCESS),
            refresh_token=create_token(user.id, TokenType.REFRESH),
        )

    async def refresh(self, refresh_token: str) -> TokenPair:
        try:
            user_id = decode_token(refresh_token, TokenType.REFRESH)
        except InvalidTokenError as exc:
            raise UnauthorizedError(str(exc)) from exc

        return TokenPair(
            access_token=create_token(user_id, TokenType.ACCESS),
            refresh_token=create_token(user_id, TokenType.REFRESH),
        )

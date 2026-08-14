from uuid import UUID

from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models import Candidate, Organization, Recruiter, Role, User
from src.auth.schemas import RegisterRequest
from src.auth.security import (create_access_token, create_refresh_token, decode_token, hash_password,
                               verify_password)


class RegistrationError(ValueError):
    """Raised for a safe, client-facing registration failure."""


async def register_user(session: AsyncSession, data: RegisterRequest) -> User:
    if data.role is Role.ADMIN:
        raise RegistrationError("Admin accounts cannot be self-registered")
    email = data.email.lower()
    if await session.scalar(select(User.id).where(User.email == email)):
        raise RegistrationError("An account with this email already exists")

    organization: Organization | None = None
    if data.role is Role.RECRUITER:
        if not data.org_name:
            raise RegistrationError("Recruiter registration requires an organization name")
        organization = await session.scalar(select(Organization).where(Organization.name == data.org_name))
        if organization is None:
            organization = Organization(name=data.org_name)
            session.add(organization)
            await session.flush()

    user = User(email=email, password_hash=hash_password(data.password), role=data.role,
                org_id=organization.id if organization else None)
    session.add(user)
    await session.flush()
    if data.role is Role.CANDIDATE:
        session.add(Candidate(user_id=user.id, full_name=data.full_name))
    else:
        session.add(Recruiter(user_id=user.id, org_id=organization.id))
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate_user(session: AsyncSession, email: str, password: str) -> User | None:
    user = await session.scalar(select(User).where(User.email == email.lower()))
    if user is None or not user.is_active or not verify_password(password, user.password_hash):
        return None
    return user


async def issue_tokens(user: User, redis: Redis) -> tuple[str, str, int]:
    access_token = create_access_token(user)
    refresh_token, token_id, ttl = create_refresh_token(user)
    await redis.set(f"auth:refresh:{token_id}", str(user.id), ex=ttl)
    return access_token, refresh_token, ttl


async def consume_refresh_token(token: str, redis: Redis) -> UUID:
    payload = decode_token(token, "refresh")
    token_id, subject = payload.get("jti"), payload.get("sub")
    if not isinstance(token_id, str) or not isinstance(subject, str):
        raise ValueError("Invalid refresh token")
    stored_subject = await redis.get(f"auth:refresh:{token_id}")
    if stored_subject != subject:
        raise ValueError("Refresh token has been revoked")
    await redis.delete(f"auth:refresh:{token_id}")
    return UUID(subject)


async def revoke_refresh_token(token: str | None, redis: Redis) -> None:
    if token is None:
        return
    try:
        payload = decode_token(token, "refresh")
    except ValueError:
        return
    token_id = payload.get("jti")
    if isinstance(token_id, str):
        await redis.delete(f"auth:refresh:{token_id}")

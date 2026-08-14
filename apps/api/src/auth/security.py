from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from src.auth.models import Role, User
from src.core.config import get_settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    return password_hash.verify(password, stored_hash)


def create_access_token(user: User) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user.id), "role": user.role.value, "org_id": str(user.org_id) if user.org_id else None,
         "type": "access", "iat": now, "exp": now + timedelta(minutes=settings.access_token_expire_minutes)},
        settings.jwt_secret, algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(user: User) -> tuple[str, str, int]:
    settings = get_settings()
    now = datetime.now(UTC)
    token_id = str(uuid4())
    expires = now + timedelta(days=settings.refresh_token_expire_days)
    token = jwt.encode(
        {"sub": str(user.id), "jti": token_id, "type": "refresh", "iat": now, "exp": expires},
        settings.jwt_secret, algorithm=settings.jwt_algorithm,
    )
    return token, token_id, int((expires - now).total_seconds())


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    settings = get_settings()
    try:
        payload: dict[str, Any] = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except InvalidTokenError as exc:
        raise ValueError("Invalid or expired token") from exc
    if payload.get("type") != expected_type:
        raise ValueError("Invalid token type")
    return payload

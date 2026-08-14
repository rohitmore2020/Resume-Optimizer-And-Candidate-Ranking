from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.dependencies import get_current_user, require_role
from src.auth.models import Role, User
from src.auth.schemas import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse, UserOut
from src.auth.service import (RegistrationError, authenticate_user, consume_refresh_token, issue_tokens,
                              register_user, revoke_refresh_token)
from src.core.config import get_settings
from src.core.db import get_db_session
from src.main_dependencies import get_redis

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


async def enforce_login_rate_limit(request: Request, email: str, redis: Redis) -> None:
    client_ip = request.client.host if request.client else "unknown"
    key = f"auth:login-limit:{client_ip}:{email.lower()}"
    attempts = await redis.incr(key)
    if attempts == 1:
        await redis.expire(key, settings.login_rate_window_seconds)
    if attempts > settings.login_rate_limit:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many login attempts")


def set_refresh_cookie(response: Response, refresh_token: str, max_age: int) -> None:
    response.set_cookie("refresh_token", refresh_token, max_age=max_age, httponly=True, secure=False,
                        samesite="lax", path="/auth")


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, response: Response, session: AsyncSession = Depends(get_db_session),
                   redis: Redis = Depends(get_redis)) -> TokenResponse:
    try:
        user = await register_user(session, data)
    except RegistrationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    access_token, refresh_token, ttl = await issue_tokens(user, redis)
    set_refresh_cookie(response, refresh_token, ttl)
    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, request: Request, response: Response, session: AsyncSession = Depends(get_db_session),
                redis: Redis = Depends(get_redis)) -> TokenResponse:
    await enforce_login_rate_limit(request, data.email, redis)
    user = await authenticate_user(session, data.email, data.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    access_token, refresh_token, ttl = await issue_tokens(user, redis)
    set_refresh_cookie(response, refresh_token, ttl)
    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest, response: Response, refresh_cookie: str | None = Cookie(default=None, alias="refresh_token"),
                  session: AsyncSession = Depends(get_db_session), redis: Redis = Depends(get_redis)) -> TokenResponse:
    token = data.refresh_token or refresh_cookie
    if token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    try:
        user_id = await consume_refresh_token(token, redis)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from None
    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    access_token, refresh_token, ttl = await issue_tokens(user, redis)
    set_refresh_cookie(response, refresh_token, ttl)
    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, refresh_cookie: str | None = Cookie(default=None, alias="refresh_token"),
                 current_user: User = Depends(get_current_user), redis: Redis = Depends(get_redis)) -> None:
    await revoke_refresh_token(refresh_cookie, redis)
    response.delete_cookie("refresh_token", path="/auth")


@router.get("/test/recruiter", include_in_schema=False)
async def recruiter_test(current_user: User = Depends(require_role(Role.RECRUITER, Role.ADMIN))) -> dict[str, str]:
    return {"status": "ok", "user_id": str(current_user.id)}

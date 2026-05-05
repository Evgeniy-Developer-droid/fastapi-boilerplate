from fastapi import Cookie, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User
from app.services.session import get_session
from app.services.user import get_user_by_id

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    bearer_token: str | None = Depends(oauth2_scheme),
    access_token: str | None = Cookie(default=None),
    session_token: str | None = Cookie(default=None),
) -> User:
    """Resolve the current user from one of three sources (in priority order):
    1. Bearer token header  → JWT
    2. access_token cookie  → JWT (browser clients that received a JWT on login)
    3. session_token cookie → DB-backed session (non-JWT browser users)
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # ── 1 & 2: JWT path ──────────────────────────────────────────────
    raw_jwt = bearer_token or access_token
    if raw_jwt:
        try:
            payload = decode_token(raw_jwt)
            if payload.get("type") != "access":
                raise credentials_exception
            user_id: str | None = payload.get("sub")
            if user_id is None:
                raise credentials_exception
        except JWTError:
            raise credentials_exception

        user = await get_user_by_id(db, int(user_id))
        if user is None:
            raise credentials_exception
        return user

    # ── 3: Session path ───────────────────────────────────────────────
    if session_token:
        session = await get_session(db, session_token)
        if session is None:
            raise credentials_exception
        user = await get_user_by_id(db, session.user_id)
        if user is None:
            raise credentials_exception
        return user

    raise credentials_exception


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    if not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    return current_user

from loguru import logger
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import select
from starlette.requests import Request

from app.core.security import hash_password, verify_password
from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.services.session import (
    create_session,
    delete_session,
    get_session,
    purge_expired_sessions,
)
from config.settings import settings

_SESSION_KEY = "admin_token"


class AdminAuthBackend(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = str(form.get("username", ""))
        password = str(form.get("password", ""))

        if not username or not password:
            return False

        async with AsyncSessionLocal() as db:
            await purge_expired_sessions(db)

            # Check whether any superuser exists yet.
            result = await db.execute(
                select(User).where(User.is_superuser.is_(True)).limit(1)
            )
            existing_superuser = result.scalar_one_or_none()

            if existing_superuser is None:
                # ── First-time setup: register the first superuser ──
                logger.warning(
                    "No superuser found — creating first superuser '%s'.", username
                )
                user = User(
                    email=f"{username}@admin.local",
                    username=username,
                    hashed_password=hash_password(password),
                    is_active=True,
                    is_superuser=True,
                )
                db.add(user)
                await db.flush()
                await db.refresh(user)
            else:
                # ── Normal login ──
                res = await db.execute(select(User).where(User.username == username))
                user = res.scalar_one_or_none()
                if user is None or not user.is_superuser or not user.is_active:
                    return False
                if not verify_password(password, user.hashed_password):
                    return False

            ip = request.client.host if request.client else None
            user_agent = request.headers.get("user-agent")
            session = await create_session(db, user.id, ip_address=ip, user_agent=user_agent)

        # Store only the opaque token in the signed Starlette session cookie.
        request.session[_SESSION_KEY] = session.token
        return True

    async def logout(self, request: Request) -> bool:
        token = request.session.get(_SESSION_KEY)
        if token:
            async with AsyncSessionLocal() as db:
                await delete_session(db, token)
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get(_SESSION_KEY)
        if not isinstance(token, str) or len(token) != 64:
            return False

        async with AsyncSessionLocal() as db:
            session = await get_session(db, token)

        if session is None:
            request.session.clear()
            return False

        return True


# Dedicated signing key — isolated from the JWT SECRET_KEY.
auth_backend = AdminAuthBackend(secret_key=settings.ADMIN_SESSION_KEY)

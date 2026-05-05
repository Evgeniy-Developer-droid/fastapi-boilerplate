import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import UserSession
from config.settings import settings


def _now() -> datetime:
    return datetime.now(UTC)


def _expires() -> datetime:
    return _now() + timedelta(hours=settings.SESSION_EXPIRE_HOURS)


async def create_session(
    db: AsyncSession,
    user_id: int,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> UserSession:
    token = secrets.token_hex(32)  # 64-char hex string
    session = UserSession(
        token=token,
        user_id=user_id,
        ip_address=ip_address,
        user_agent=user_agent,
        expires_at=_expires(),
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def get_session(db: AsyncSession, token: str) -> UserSession | None:
    result = await db.execute(
        select(UserSession).where(
            UserSession.token == token,
            UserSession.expires_at > _now(),
        )
    )
    return result.scalar_one_or_none()


async def delete_session(db: AsyncSession, token: str) -> None:
    await db.execute(delete(UserSession).where(UserSession.token == token))
    await db.commit()


async def delete_user_sessions(db: AsyncSession, user_id: int) -> None:
    """Invalidate all sessions for a user (e.g. password change, ban)."""
    await db.execute(delete(UserSession).where(UserSession.user_id == user_id))
    await db.commit()


async def purge_expired_sessions(db: AsyncSession) -> None:
    await db.execute(delete(UserSession).where(UserSession.expires_at < _now()))
    await db.commit()

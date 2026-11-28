from datetime import datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.personnel import Account, AuthSession


async def lock_account(db: AsyncSession, login: str) -> Account | None:
    return await db.scalar(select(Account).where(Account.login == login).with_for_update())


def current_sessions(now: datetime):
    return (select(AuthSession, Account.employee_id)
            .join(Account, AuthSession.account_id == Account.id)
            .where(Account.is_active.is_(True), AuthSession.revoked_at.is_(None),
                   AuthSession.expires_at > now))


async def employee_for_session(db: AsyncSession, account_id: int, sid: UUID, now: datetime) -> int | None:
    query = current_sessions(now).where(AuthSession.account_id == account_id, AuthSession.id == sid)
    row = (await db.execute(query)).one_or_none()
    return row.employee_id if row else None


async def session_for_refresh(db: AsyncSession, digest: str, now: datetime) -> AuthSession | None:
    return await db.scalar(current_sessions(now).where(AuthSession.refresh_token_hash == digest))


async def revoke_for_login(db: AsyncSession, account_id: int, now: datetime) -> None:
    await db.execute(update(AuthSession)
                     .where(AuthSession.account_id == account_id, AuthSession.revoked_at.is_(None))
                     .values(revoked_at=now))


async def revoke(db: AsyncSession, condition, now: datetime) -> bool:
    statement = (update(AuthSession).where(condition, AuthSession.revoked_at.is_(None))
                 .values(revoked_at=now).returning(AuthSession.id))
    return (await db.scalar(statement)) is not None

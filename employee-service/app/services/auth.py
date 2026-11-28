import asyncio
from datetime import UTC, datetime, timedelta
import math
import secrets
from uuid import uuid4

from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import issue_access, passwords, read_access, refresh_hash
from app.models.personnel import AuthSession
from app.repositories import accounts
from app.schemas.personnel import AccessToken


class InvalidCredentials(Exception):
    pass


def access_for(session: AuthSession, now: datetime, settings: Settings) -> AccessToken:
    ttl = min(settings.access_ttl, math.ceil((session.expires_at - now).total_seconds()))
    return AccessToken(access_token=issue_access(session.account_id, session.id, now, ttl,
                                               settings.jwt_secret), expires_in=ttl)


async def login(db: AsyncSession, settings: Settings, login_name: str, password: str,
                dummy_hash: str) -> tuple[AccessToken, str]:
    # Блокировка аккаунта сохраняет одну активную сессию даже при двух одновременных входах.
    async with db.begin():
        account = await accounts.lock_account(db, login_name)
        stored_hash = account.password_hash if account else dummy_hash
        matches = await asyncio.to_thread(passwords.verify, password, stored_hash)
        if not matches or not account or not account.is_active:
            raise InvalidCredentials

        now = datetime.now(UTC)
        await accounts.revoke_for_login(db, account.id, now)
        refresh = secrets.token_urlsafe(48)
        session = AuthSession(id=uuid4(), account_id=account.id, refresh_token_hash=refresh_hash(refresh),
                              expires_at=now + timedelta(seconds=settings.refresh_ttl))
        db.add(session)
        access = access_for(session, now, settings)
    return access, refresh


async def refresh_access(db: AsyncSession, settings: Settings, token: str | None) -> AccessToken:
    if not token:
        raise InvalidCredentials
    now = datetime.now(UTC)
    session = await accounts.session_for_refresh(db, refresh_hash(token), now)
    if not session:
        raise InvalidCredentials
    return access_for(session, now, settings)


async def identify(db: AsyncSession, settings: Settings, token: str) -> int | None:
    claims = read_access(token, settings.jwt_secret)
    if claims is None:
        return None
    account_id, sid = claims
    return await accounts.employee_for_session(db, account_id, sid, datetime.now(UTC))


async def logout(db: AsyncSession, settings: Settings, refresh: str | None, bearer: str | None):
    claims = read_access(bearer, settings.jwt_secret) if bearer else None
    now = datetime.now(UTC)
    async with db.begin():
        if claims:
            account_id, sid = claims
            current = and_(AuthSession.id == sid, AuthSession.account_id == account_id)
            if await accounts.revoke(db, current, now):
                return
        if refresh:
            await accounts.revoke(db, AuthSession.refresh_token_hash == refresh_hash(refresh), now)

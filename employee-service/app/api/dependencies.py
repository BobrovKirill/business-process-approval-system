import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.services.auth import identify


async def database(request: Request):
    async with request.app.state.sessions() as db:
        yield db


def settings(request: Request) -> Settings:
    return request.app.state.settings


DB = Annotated[AsyncSession, Depends(database)]
Config = Annotated[Settings, Depends(settings)]
Bearer = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]


async def signed_in(db: DB, config: Config, bearer: Bearer) -> int:
    employee_id = await identify(db, config, bearer.credentials) if bearer else None
    if employee_id is None:
        raise HTTPException(401, "Требуется вход", headers={"WWW-Authenticate": "Bearer"})
    return employee_id


def trusted_service(config: Config, key: Annotated[str | None, Header(alias="X-Service-Key")] = None):
    if not key or not secrets.compare_digest(key.encode(), config.service_key.encode()):
        raise HTTPException(403, "Требуется служебный ключ")


def trusted_browser(request: Request, config: Config):
    origin = request.headers.get("origin")
    if origin is not None and origin not in {config.public_origin, config.angular_origin}:
        raise HTTPException(403, "Источник запроса не разрешён")
    if origin is None and request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "Источник запроса не разрешён")

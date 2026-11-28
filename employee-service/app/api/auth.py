from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from app.api.dependencies import Bearer, Config, DB, signed_in, trusted_browser
from app.repositories.employees import get_profile
from app.schemas.personnel import AccessToken, EmployeeProfile, LoginRequest
from app.services import auth


router = APIRouter(prefix="/employee", tags=["Сотрудник"])
auth_router = APIRouter(prefix="/employee/auth", tags=["Вход"], dependencies=[Depends(trusted_browser)])
REFRESH_COOKIE = "employee_refresh"
COOKIE_PATH = "/employee/auth"


@auth_router.post("/login")
async def login(data: LoginRequest, request: Request, response: Response, db: DB, config: Config) -> AccessToken:
    try:
        access, refresh = await auth.login(db, config, data.login, data.password, request.app.state.dummy_hash)
    except auth.InvalidCredentials:
        raise HTTPException(401, "Неверный логин или пароль")
    response.set_cookie(REFRESH_COOKIE, refresh, max_age=config.refresh_ttl, path=COOKIE_PATH,
                        httponly=True, secure=config.public_origin.startswith("https://"), samesite="lax")
    return access


@auth_router.post("/refresh")
async def refresh(request: Request, db: DB, config: Config) -> AccessToken:
    try:
        return await auth.refresh_access(db, config, request.cookies.get(REFRESH_COOKIE))
    except auth.InvalidCredentials:
        raise HTTPException(401, "Сессия завершена")


@auth_router.post("/logout", status_code=204)
async def logout(request: Request, db: DB, config: Config, bearer: Bearer) -> Response:
    await auth.logout(db, config, request.cookies.get(REFRESH_COOKIE), bearer.credentials if bearer else None)
    response = Response(status_code=204)
    response.delete_cookie(REFRESH_COOKIE, path=COOKIE_PATH, httponly=True,
                           secure=config.public_origin.startswith("https://"), samesite="lax")
    return response


@router.get("/profile/me")
async def my_profile(db: DB, employee_id: Annotated[int, Depends(signed_in)]) -> EmployeeProfile:
    profile = await get_profile(db, employee_id)
    if profile is None:
        raise HTTPException(404, "Профиль не найден")
    return profile

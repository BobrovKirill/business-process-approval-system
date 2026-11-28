import asyncio
from contextlib import asynccontextmanager
import secrets

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import auth, internal, pages
from app.core.config import Settings
from app.core.database import connect
from app.core.security import passwords
from app.services.directory import EmployeeDirectory


def create_app():
    config = Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine, app.state.sessions = connect(config.database_url)
        app.state.settings = config
        app.state.directory = EmployeeDirectory()
        try:
            app.state.dummy_hash = await asyncio.to_thread(passwords.hash, secrets.token_urlsafe())
            yield
        finally:
            await engine.dispose()

    app = FastAPI(title="Кадровый сервис", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=[config.angular_origin], allow_credentials=True,
                       allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])

    @app.middleware("http")
    async def response_headers(request: Request, call_next):
        response = await call_next(request)
        if not request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    app.include_router(pages.router)
    app.include_router(auth.auth_router)
    app.include_router(auth.router)
    app.include_router(internal.router)
    app.mount("/static", StaticFiles(directory=pages.STATIC), name="static")
    return app

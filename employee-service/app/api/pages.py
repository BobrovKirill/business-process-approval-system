from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse

from app.api.dependencies import Config


router = APIRouter(include_in_schema=False)
STATIC = Path(__file__).resolve().parents[1] / "static"
TEMPLATE = (STATIC / "index.html").read_text(encoding="utf-8")


def return_url(path: str, angular_origin: str) -> str:
    if not path.startswith("/") or path.startswith("//") or "\\" in path:
        return ""
    if any(ord(char) < 32 or ord(char) == 127 for char in path):
        return ""
    route = urlsplit(path).path
    if not re.fullmatch(r"/(?:tickets(?:/[A-Za-z0-9_-]+)?|employees)?", route):
        return ""
    return angular_origin + path


@router.get("/", response_class=HTMLResponse)
@router.get("/login", response_class=HTMLResponse)
async def page(config: Config, return_to: str = Query("", alias="returnTo")):
    return (TEMPLATE.replace("__APP_HOME__", escape(config.angular_origin + "/tickets", quote=True))
            .replace("__RETURN_TO__", escape(return_url(return_to, config.angular_origin), quote=True)))

"""Создаёт локальные настройки Docker и кадрового сервиса при первом запуске."""

import os
from pathlib import Path
import secrets
from urllib.parse import quote

SERVICE = Path(__file__).resolve().parents[1]
ROOT_ENV = SERVICE.parent / ".env"
SERVICE_ENV = SERVICE / ".env"


def write_new(path: Path, content: str):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        stream.write(content)


def main():
    if SERVICE_ENV.exists():
        if not ROOT_ENV.exists():
            raise SystemExit("Сохранён employee-service/.env. Для Docker восстановите корневой .env "
                             "с POSTGRES_PASSWORD, EMPLOYEE_DB_PASSWORD и POSTGRES_PORT этого стенда.")
        print("Локальные настройки уже созданы.")
        return
    if not ROOT_ENV.exists():
        write_new(ROOT_ENV, f"POSTGRES_PASSWORD={secrets.token_hex(32)}\n"
                            f"EMPLOYEE_DB_PASSWORD={secrets.token_hex(24)}\nPOSTGRES_PORT=55432\n")
    settings = dict(line.split("=", 1) for line in ROOT_ENV.read_text().splitlines()
                    if line.strip() and not line.lstrip().startswith("#") and "=" in line)
    password = quote(settings["EMPLOYEE_DB_PASSWORD"], safe="")
    port = int(settings.get("POSTGRES_PORT", "55432"))
    url = f"postgresql+asyncpg://employee_service:{password}@localhost:{port}/employee_db"
    lines = (SERVICE / ".env.example").read_text().splitlines()
    lines = [f"EMPLOYEE_DATABASE_URL={url}" if line.startswith("EMPLOYEE_DATABASE_URL=") else line
             for line in lines]
    for name in ("EMPLOYEE_JWT_SECRET", "EMPLOYEE_SERVICE_KEY"):
        lines.append(f"{name}={secrets.token_urlsafe(48)}")
    write_new(SERVICE_ENV, "\n".join(lines) + "\n")
    print("Локальные настройки Docker и кадрового сервиса готовы.")


if __name__ == "__main__":
    main()

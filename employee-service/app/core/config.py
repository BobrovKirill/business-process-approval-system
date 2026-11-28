from dataclasses import dataclass
import os
from urllib.parse import urlsplit


def database_url() -> str:
    return os.environ["EMPLOYEE_DATABASE_URL"]


def origin(variable: str, default: str) -> str:
    value = os.getenv(variable, default).rstrip("/")
    parts = urlsplit(value)
    if (parts.scheme not in {"http", "https"} or not parts.hostname or parts.username
            or parts.password or parts.path or parts.query or parts.fragment):
        raise ValueError(f"{variable} должен содержать только схему, хост и порт")
    return value


def secret(variable: str) -> str:
    value = os.environ[variable]
    if len(value.encode()) < 32:
        raise ValueError(f"{variable} должен содержать не менее 32 байт")
    return value


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    service_key: str
    public_origin: str
    angular_origin: str
    access_ttl: int
    refresh_ttl: int

    @classmethod
    def from_env(cls):
        access_ttl = int(os.getenv("ACCESS_TTL_SECONDS", "604800"))
        refresh_ttl = int(os.getenv("REFRESH_TTL_SECONDS", "1209600"))
        if not 0 < access_ttl <= refresh_ttl:
            raise ValueError("Проверьте ACCESS_TTL_SECONDS и REFRESH_TTL_SECONDS")
        return cls(
            database_url(), secret("EMPLOYEE_JWT_SECRET"), secret("EMPLOYEE_SERVICE_KEY"),
            origin("EMPLOYEE_PUBLIC_ORIGIN", "http://localhost:8000"),
            origin("ANGULAR_ORIGIN", "http://localhost:4200"),
            access_ttl, refresh_ttl,
        )

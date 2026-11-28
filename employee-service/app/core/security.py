from datetime import datetime, timedelta
from hashlib import sha256
from uuid import UUID, uuid4

import jwt
from pwdlib import PasswordHash


passwords = PasswordHash.recommended()
ISSUER = "employee-service"
AUDIENCE = "business-process-approval-system"


def refresh_hash(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def issue_access(account_id: int, sid: UUID, now: datetime, ttl: int, secret: str) -> str:
    return jwt.encode(
        {"sub": str(account_id), "sid": str(sid), "jti": str(uuid4()), "iat": now,
         "exp": now + timedelta(seconds=ttl), "iss": ISSUER, "aud": AUDIENCE},
        secret, algorithm="HS256",
    )


def read_access(token: str, secret: str) -> tuple[int, UUID] | None:
    try:
        data = jwt.decode(token, secret, algorithms=["HS256"], issuer=ISSUER, audience=AUDIENCE,
                          options={"require": ["sub", "sid", "iat", "exp", "iss", "aud"]})
        return int(data["sub"]), UUID(data["sid"])
    except (jwt.InvalidTokenError, TypeError, ValueError, AttributeError):
        return None

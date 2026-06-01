from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import os

import jwt
from fastapi import HTTPException, status


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "replace-this-secret-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


@dataclass(frozen=True)
class User:
    username: str
    password_hash: str
    permissions: frozenset[str]


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


USERS = {
    "editor": User(
        username="editor",
        password_hash=hash_password("editor-password"),
        permissions=frozenset({"articles:read", "articles:write"}),
    ),
    "reader": User(
        username="reader",
        password_hash=hash_password("reader-password"),
        permissions=frozenset({"articles:read"}),
    ),
}


def authenticate_user(username: str, password: str) -> User | None:
    user = USERS.get(username)
    if user is None:
        return None

    password_matches = hmac.compare_digest(user.password_hash, hash_password(password))
    return user if password_matches else None


def create_access_token(user: User) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": user.username,
        "permissions": sorted(user.permissions),
        "exp": expires_at,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
    except jwt.InvalidTokenError as error:
        raise credentials_error from error

    if not isinstance(username, str) or username not in USERS:
        raise credentials_error

    return USERS[username]

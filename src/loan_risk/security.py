# SPDX-License-Identifier: MIT
"""Identity and access: JWT bearer tokens (OIDC-style), role-based access, SCIM 2.0 provisioning.

In production an identity provider (e.g. Microsoft Entra ID via OIDC/SAML) issues the token and a
SCIM connector provisions users. Here a small in-process directory plays both roles so the whole
flow can be tested end to end.
"""

from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

ISSUER = "https://login.loan-risk-reporter.example"
AUDIENCE = "loan-risk-api"
ROLE_ORDER = {"viewer": 1, "analyst": 2, "admin": 3}

_bearer = HTTPBearer(auto_error=False)


def _secret() -> str:
    secret = os.getenv("JWT_SECRET")
    if secret:
        return secret
    if os.getenv("APP_ENV", "dev") == "production":
        raise RuntimeError("JWT_SECRET must be set in production")
    return "dev-only-not-a-secret-change-me-0123456789"


# ---------------------------------------------------------------- SCIM 2.0 directory
class ScimName(BaseModel):
    givenName: str = ""
    familyName: str = ""


class ScimUser(BaseModel):
    schemas: list[str] = ["urn:ietf:params:scim:schemas:core:2.0:User"]
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userName: str
    name: ScimName = ScimName()
    active: bool = True
    roles: list[dict[str, str]] = []


DIRECTORY: dict[str, ScimUser] = {}


def seed_directory() -> None:
    DIRECTORY.clear()
    for user, role in (
        ("ava.viewer", "viewer"),
        ("sam.analyst", "analyst"),
        ("ops.admin", "admin"),
    ):
        u = ScimUser(userName=user, roles=[{"value": role, "primary": "true"}])
        DIRECTORY[u.userName] = u


def user_role(user: ScimUser) -> str:
    return user.roles[0]["value"] if user.roles else "viewer"


# ---------------------------------------------------------------- tokens
def issue_token(username: str, minutes: int = 30) -> str:
    user = DIRECTORY.get(username)
    if not user or not user.active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "unknown or deprovisioned user")
    now = datetime.now(UTC)
    claims = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": user.id,
        "preferred_username": user.userName,
        "roles": [user_role(user)],
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(claims, _secret(), algorithm="HS256")


def decode(token: str) -> dict[str, Any]:
    return jwt.decode(token, _secret(), algorithms=["HS256"], audience=AUDIENCE, issuer=ISSUER)


def require(role: str):
    """FastAPI dependency: caller must hold `role` or a higher one."""

    def checker(
        creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    ) -> dict[str, Any]:
        if creds is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing bearer token")
        try:
            claims = decode(creds.credentials)
        except jwt.PyJWTError as exc:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"invalid token: {exc}") from exc
        username = claims.get("preferred_username", "")
        user = DIRECTORY.get(username)
        if user is None or not user.active:  # deprovisioned users lose access immediately
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "user is not active")
        held = max((ROLE_ORDER.get(r, 0) for r in claims.get("roles", [])), default=0)
        if held < ROLE_ORDER[role]:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"requires role '{role}'")
        return claims

    return checker

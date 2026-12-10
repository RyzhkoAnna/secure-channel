import os

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

ISSUER = os.getenv("OIDC_ISSUER", "http://localhost:8080/realms/oidc-lab")
AUDIENCE = os.getenv("OIDC_AUDIENCE", "lab-api")
JWKS_URL = os.getenv("OIDC_JWKS_URL", f"{ISSUER}/protocol/openid-connect/certs")

_bearer = HTTPBearer(auto_error=False)
# Клієнт завантажує публічні ключі realm і кешує їх
_jwks_client = PyJWKClient(JWKS_URL)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"}
    )


def require_access_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    if credentials is None:
        raise _unauthorized("Missing bearer token")
    token = credentials.credentials
    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=AUDIENCE,
            issuer=ISSUER,
            options={"require": ["exp", "iss", "aud"]},
        )
    except jwt.PyJWTError:
        raise _unauthorized("Invalid token")

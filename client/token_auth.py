import os
import time

import httpx

TOKEN_URL = os.getenv(
    "KEYCLOAK_TOKEN_URL",
    "http://localhost:8080/realms/oidc-lab/protocol/openid-connect/token",
)
CLIENT_ID = os.getenv("LAB_CONSOLE_CLIENT_ID", "lab-console")
# запас у секундах: токен оновлюється трохи раніше, ніж спливе його строк
EXPIRY_MARGIN_SECONDS = 10


class TokenRequestError(Exception):
    pass


class TokenProvider:
    def __init__(self, token_url: str, client_id: str, client_secret: str) -> None:
        self._token_url = token_url
        self._client_id = client_id
        self._client_secret = client_secret
        self._token: str | None = None
        self._expires_at = 0.0

    def get_token(self) -> str:
        if self._token is None or time.monotonic() >= self._expires_at:
            self._token = self._request_token()
        return self._token

    def _request_token(self) -> str:
        response = httpx.post(
            self._token_url,
            auth=(self._client_id, self._client_secret),
            data={"grant_type": "client_credentials"},
        )
        if response.status_code != 200:
            raise TokenRequestError(
                f"Keycloak returned {response.status_code}: {response.text}"
            )
        body = response.json()
        self._expires_at = (
            time.monotonic() + body["expires_in"] - EXPIRY_MARGIN_SECONDS
        )
        return body["access_token"]


class BearerAuth(httpx.Auth):
    """Додає заголовок Authorization до кожного запиту клієнта."""

    def __init__(self, provider: TokenProvider) -> None:
        self._provider = provider

    def auth_flow(self, request: httpx.Request):
        request.headers["Authorization"] = f"Bearer {self._provider.get_token()}"
        yield request


def create_token_provider() -> TokenProvider:
    secret = os.getenv("LAB_CONSOLE_CLIENT_SECRET")
    if not secret:
        raise SystemExit("Set the LAB_CONSOLE_CLIENT_SECRET environment variable")
    return TokenProvider(TOKEN_URL, CLIENT_ID, secret)

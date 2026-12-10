import json
import uuid
from dataclasses import dataclass

import httpx

from crypto_common.aes_service import AesService
from crypto_common.hash_service import HashService
from crypto_common.models import AesKey
from crypto_common.rsa_service import RsaService
from token_auth import BearerAuth, TokenProvider

SESSION_EXPIRED_STATUS = 440


class SessionExpiredError(Exception):
    pass


@dataclass
class ClientSession:
    session_id: str
    aes_key: AesKey


class SecureChannelClient:
    def __init__(self, base_url: str, token_provider: TokenProvider) -> None:
        self._http = httpx.Client(base_url=base_url, auth=BearerAuth(token_provider))
        self._rsa = RsaService()
        self._aes = AesService()
        self._hash_service = HashService()
        self._session: ClientSession | None = None

    def send_message(self, text: str) -> tuple[str, str]:
        if self._session is None:
            self._session = self._open_session()
        try:
            reply = self._send_encrypted_message(self._session, text)
        except SessionExpiredError:
            self._session = self._open_session()
            reply = self._send_encrypted_message(self._session, text)
        return reply, self._session.session_id

    def _open_session(self) -> ClientSession:
        rsa_id, public_key = self._get_public_key()
        aes_key = self._aes.generate_secret_key()
        session_id = str(uuid.uuid4())
        self._create_session(rsa_id, public_key, session_id, aes_key)
        return ClientSession(session_id, aes_key)

    def _get_public_key(self) -> tuple[int, str]:
        response = self._http.get("/api/secure-channel/public-key")
        response.raise_for_status()
        return int(response.headers["x-rsa-id"]), response.json()["public_key"]

    def _create_session(
        self, rsa_id: int, public_key: str, session_id: str, aes_key: AesKey
    ) -> None:
        payload = json.dumps(
            {"session_id": session_id, "key": aes_key.key, "iv": aes_key.iv}
        )
        encrypted = self._rsa.encrypt(public_key, payload)
        response = self._http.post(
            "/api/secure-channel/session",
            headers={"x-rsa-id": str(rsa_id)},
            json={"data": encrypted},
        )
        response.raise_for_status()

    def _send_encrypted_message(self, session: ClientSession, text: str) -> str:
        encrypted = self._aes.encrypt(session.aes_key, text)
        response = self._http.post(
            "/api/secure-channel/message",
            headers={
                "x-session-id": session.session_id,
                "x-hash": self._hash_service.compute_hash(text),
            },
            json={"data": encrypted},
        )
        if response.status_code == SESSION_EXPIRED_STATUS:
            raise SessionExpiredError()
        response.raise_for_status()
        return self._aes.decrypt(session.aes_key, response.json()["data"])
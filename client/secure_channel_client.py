import json
import uuid

import httpx

from crypto_common.aes_service import AesService
from crypto_common.models import AesKey
from crypto_common.rsa_service import RsaService


class SecureChannelClient:
    def __init__(self, base_url: str) -> None:
        self._http = httpx.Client(base_url=base_url)
        self._rsa = RsaService()
        self._aes = AesService()

    def send_message(self, text: str) -> tuple[str, str]:
        rsa_id, public_key = self._get_public_key()
        aes_key = self._aes.generate_secret_key()
        session_id = str(uuid.uuid4())
        self._create_session(rsa_id, public_key, session_id, aes_key)
        reply = self._send_encrypted_message(session_id, aes_key, text)
        return reply, session_id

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

    def _send_encrypted_message(
        self, session_id: str, aes_key: AesKey, text: str
    ) -> str:
        encrypted = self._aes.encrypt(aes_key, text)
        response = self._http.post(
            "/api/secure-channel/message",
            headers={"x-session-id": session_id},
            json={"data": encrypted},
        )
        response.raise_for_status()
        return self._aes.decrypt(aes_key, response.json()["data"])
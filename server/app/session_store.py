from threading import Lock

from crypto_common.models import AesKey


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, AesKey] = {}
        self._lock = Lock()

    def save(self, session_id: str, aes_key: AesKey) -> None:
        with self._lock:
            self._sessions[session_id] = aes_key

    def get(self, session_id: str) -> AesKey | None:
        return self._sessions.get(session_id)
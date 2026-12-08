from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock

from crypto_common.models import AesKey


@dataclass
class Session:
    session_id: str
    aes_key: AesKey
    expired_at: datetime
    is_valid: bool = True

    def is_expired(self, now: datetime) -> bool:
        return now > self.expired_at

    def is_active(self, now: datetime) -> bool:
        return self.is_valid and not self.is_expired(now)


class SessionStore:
    def __init__(self, lifetime: timedelta) -> None:
        self._lifetime = lifetime
        self._sessions: dict[str, Session] = {}
        self._lock = Lock()

    def save(self, session_id: str, aes_key: AesKey) -> Session:
        session = Session(
            session_id=session_id,
            aes_key=aes_key,
            expired_at=datetime.now(timezone.utc) + self._lifetime,
        )
        with self._lock:
            self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> Session | None:
        return self._sessions.get(session_id)

    def get_all(self) -> list[Session]:
        with self._lock:
            return list(self._sessions.values())

    def invalidate(self, session_id: str) -> None:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is not None:
                session.is_valid = False
import secrets
from threading import Lock

from crypto_common.models import RsaKeys


class KeyStore:
    def __init__(self) -> None:
        self._keys: dict[int, RsaKeys] = {}
        self._next_id = 1
        self._lock = Lock()

    def add(self, keys: RsaKeys) -> int:
        with self._lock:
            key_id = self._next_id
            self._next_id += 1
            self._keys[key_id] = keys
            return key_id

    def get(self, key_id: int) -> RsaKeys | None:
        return self._keys.get(key_id)

    def get_random(self) -> tuple[int, RsaKeys]:
        with self._lock:
            key_id = secrets.choice(list(self._keys))
            return key_id, self._keys[key_id]
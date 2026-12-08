import hashlib
import hmac


class HashService:
    def compute_hash(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def verify(self, text: str, expected_hash: str) -> bool:
        actual = self.compute_hash(text).encode("utf-8")
        expected = expected_hash.lower().encode("utf-8")
        return hmac.compare_digest(actual, expected)
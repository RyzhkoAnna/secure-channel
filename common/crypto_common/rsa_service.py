import base64

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from crypto_common.models import RsaKeys

_OAEP = padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None,
)


class RsaService:
    def generate_crypto_keys(self) -> RsaKeys:
        private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        private_der = private.private_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        public_der = private.public_key().public_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        return RsaKeys(
            public_key=base64.b64encode(public_der).decode("ascii"),
            private_key=base64.b64encode(private_der).decode("ascii"),
        )

    def encrypt(self, public_key: str, plain_text: str) -> str:
        key = serialization.load_der_public_key(base64.b64decode(public_key))
        cipher = key.encrypt(plain_text.encode("utf-8"), _OAEP)
        return base64.b64encode(cipher).decode("ascii")

    def decrypt(self, private_key: str, cipher_text: str) -> str:
        key = serialization.load_der_private_key(
            base64.b64decode(private_key), password=None
        )
        plain = key.decrypt(base64.b64decode(cipher_text), _OAEP)
        return plain.decode("utf-8")
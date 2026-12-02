import base64

import pytest

from crypto_common.rsa_service import RsaService


@pytest.fixture(scope="module")
def service():
    return RsaService()


@pytest.fixture(scope="module")
def keys(service):
    return service.generate_crypto_keys()


def test_generate_returns_base64_keys(keys):
    assert base64.b64decode(keys.public_key)
    assert base64.b64decode(keys.private_key)
    assert keys.public_key != keys.private_key


def test_encrypt_then_decrypt_returns_original(service, keys):
    text = "Привіт, сервер! Hello 123"
    cipher = service.encrypt(keys.public_key, text)
    assert service.decrypt(keys.private_key, cipher) == text


def test_cipher_text_differs_from_plain_text(service, keys):
    text = "secret"
    assert service.encrypt(keys.public_key, text) != text


def test_same_text_gives_different_cipher_each_time(service, keys):
    first = service.encrypt(keys.public_key, "secret")
    second = service.encrypt(keys.public_key, "secret")
    assert first != second


def test_decrypt_with_wrong_private_key_fails(service, keys):
    other = service.generate_crypto_keys()
    cipher = service.encrypt(keys.public_key, "secret")
    with pytest.raises(ValueError):
        service.decrypt(other.private_key, cipher)


def test_encrypt_too_long_text_fails(service, keys):
    with pytest.raises(ValueError):
        service.encrypt(keys.public_key, "a" * 191)
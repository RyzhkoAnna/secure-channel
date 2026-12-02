import base64

import pytest

from crypto_common.aes_service import AesService
from crypto_common.models import AesKey


@pytest.fixture(scope="module")
def service():
    return AesService()


@pytest.fixture
def aes_key(service):
    return service.generate_secret_key()


def test_generate_returns_key_and_iv_of_correct_size(aes_key):
    assert len(base64.b64decode(aes_key.key)) == 32
    assert len(base64.b64decode(aes_key.iv)) == 16


def test_each_generation_gives_new_key_and_iv(service):
    first = service.generate_secret_key()
    second = service.generate_secret_key()
    assert first.key != second.key
    assert first.iv != second.iv


def test_encrypt_then_decrypt_returns_original(service, aes_key):
    text = "Привіт, сервер! Hello 123"
    cipher = service.encrypt(aes_key, text)
    assert service.decrypt(aes_key, cipher) == text


def test_empty_text_and_long_text_survive_round_trip(service, aes_key):
    for text in ("", "a" * 1000):
        cipher = service.encrypt(aes_key, text)
        assert service.decrypt(aes_key, cipher) == text


def test_cipher_text_differs_from_plain_text(service, aes_key):
    assert service.encrypt(aes_key, "secret") != "secret"


def test_same_key_and_iv_give_same_cipher_text(service, aes_key):
    first = service.encrypt(aes_key, "secret")
    second = service.encrypt(aes_key, "secret")
    assert first == second


def test_different_iv_gives_different_cipher_text(service, aes_key):
    other_iv = AesKey(key=aes_key.key, iv=service.generate_secret_key().iv)
    assert service.encrypt(aes_key, "secret") != service.encrypt(other_iv, "secret")


def test_decrypt_with_wrong_key_fails(service, aes_key):
    cipher = service.encrypt(aes_key, "secret")
    with pytest.raises(ValueError):
        service.decrypt(service.generate_secret_key(), cipher)
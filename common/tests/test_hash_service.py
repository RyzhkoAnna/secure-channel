import pytest

from crypto_common.hash_service import HashService


@pytest.fixture(scope="module")
def service():
    return HashService()


def test_hash_matches_known_sha256_value(service):
    assert service.compute_hash("abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_hash_of_empty_string_matches_known_value(service):
    assert service.compute_hash("") == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    )


def test_same_text_gives_same_hash(service):
    assert service.compute_hash("Hello") == service.compute_hash("Hello")


def test_one_changed_character_gives_different_hash(service):
    assert service.compute_hash("Hello") != service.compute_hash("Hellp")


def test_hash_has_fixed_length_for_any_input(service):
    assert len(service.compute_hash("a")) == 64
    assert len(service.compute_hash("a" * 10_000)) == 64


def test_hash_works_with_non_ascii_text(service):
    assert len(service.compute_hash("Привіт, світе")) == 64


def test_verify_accepts_correct_hash(service):
    assert service.verify("Hello", service.compute_hash("Hello")) is True


def test_verify_rejects_hash_of_modified_text(service):
    assert service.verify("Hello!", service.compute_hash("Hello")) is False


def test_verify_rejects_garbage_hash(service):
    assert service.verify("Hello", "not-a-hash") is False


def test_verify_rejects_non_ascii_hash_without_error(service):
    assert service.verify("Hello", "хеш") is False
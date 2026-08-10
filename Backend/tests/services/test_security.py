"""app/services/security.py (PBKDF2 기반 비밀번호 해시) 테스트."""

from app.services.security import hash_password, verify_password


def test_hash_password_uses_random_salt() -> None:
    """같은 비밀번호라도 매번 다른 salt로 인해 해시 결과가 달라진다."""
    first = hash_password("1234")
    second = hash_password("1234")

    assert first != second


def test_verify_password_with_correct_password() -> None:
    """올바른 비밀번호는 검증에 성공한다."""
    password_hash = hash_password("secret")

    assert verify_password("secret", password_hash) is True


def test_verify_password_with_wrong_password() -> None:
    """틀린 비밀번호는 검증에 실패한다."""
    password_hash = hash_password("secret")

    assert verify_password("wrong", password_hash) is False


def test_verify_password_with_malformed_hash_returns_false() -> None:
    """형식이 깨진 해시 문자열은 예외 없이 실패로 처리된다."""
    assert verify_password("secret", "not-a-valid-hash") is False

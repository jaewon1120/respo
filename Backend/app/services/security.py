"""비밀번호 해시/검증 유틸리티.

stdlib(hashlib.pbkdf2_hmac)만 사용해 salt를 포함한 PBKDF2-HMAC-SHA256 해시를 적용한다.
외부 패키지(bcrypt, argon2 등)는 추가하지 않는다.
"""

import hashlib
import hmac
import secrets

_ALGORITHM = "sha256"
_ITERATIONS = 600_000
_SALT_BYTES = 16


def hash_password(password: str) -> str:
    """비밀번호를 랜덤 salt와 함께 PBKDF2-HMAC-SHA256으로 해시한다.

    반환값은 "반복횟수$salt$digest" 형식의 단일 문자열이며,
    반복 횟수를 함께 저장해두면 나중에 _ITERATIONS를 올려도 기존 값과 호환된다.
    """
    salt = secrets.token_hex(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        _ALGORITHM, password.encode("utf-8"), salt.encode("utf-8"), _ITERATIONS
    )
    return f"{_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    """평문 비밀번호가 저장된 해시와 일치하는지 확인한다."""
    try:
        iterations_str, salt, digest_hex = password_hash.split("$", 2)
        iterations = int(iterations_str)
    except ValueError:
        return False

    expected = hashlib.pbkdf2_hmac(
        _ALGORITHM, password.encode("utf-8"), salt.encode("utf-8"), iterations
    )
    return hmac.compare_digest(expected.hex(), digest_hex)

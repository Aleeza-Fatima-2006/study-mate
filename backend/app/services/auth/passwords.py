"""Password hashing with Argon2id (ADR-0005). The only module that imports `argon2`.

A hash looks like `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`: the algorithm, its cost
parameters and a random salt are all stored inside it, so verifying needs nothing else.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_hasher = PasswordHasher()  # RFC 9106 low-memory defaults: t=3, m=64 MiB, p=4


def hash_password(password: str) -> str:
    """One-way hash with a fresh random salt. CPU-heavy: call it in a worker thread."""
    return _hasher.hash(password)


def verify_password(hashed: str, password: str) -> bool:
    """True if `password` matches `hashed`. Never raises for a wrong or malformed hash."""
    try:
        return _hasher.verify(hashed, password)
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(hashed: str) -> bool:
    """True if `hashed` was made with weaker parameters than the current ones."""
    return _hasher.check_needs_rehash(hashed)

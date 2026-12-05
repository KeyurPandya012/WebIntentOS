import hashlib
import hmac

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

password_hasher = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)
DUMMY_HASH = password_hasher.hash('timing-only-not-an-account')


def verify_password(encoded: str, password: str):
    try:
        return password_hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def digest(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def csrf_token(raw_session: str, secret: str):
    return hmac.new(secret.encode(), ('csrf:' + raw_session).encode(), hashlib.sha256).hexdigest()

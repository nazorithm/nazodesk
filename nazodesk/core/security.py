"""Security utilities: password hashing, symmetric encryption, and OS keyring access."""

from __future__ import annotations

import keyring
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from cryptography.fernet import Fernet, InvalidToken
from keyring.errors import KeyringError

from nazodesk.config.constants import APP_IDENTIFIER
from nazodesk.core.exceptions import SecurityError

_password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
)


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    if not password:
        raise SecurityError("Password must not be empty.")
    try:
        return _password_hasher.hash(password)
    except Exception as exc:
        raise SecurityError("Failed to hash password.") from exc


def verify_password(password_hash: str, password: str) -> bool:
    """Verify a plaintext password against a stored Argon2id hash."""
    if not password_hash or not password:
        return False
    try:
        return bool(_password_hasher.verify(password_hash, password))
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False
    except Exception as exc:
        raise SecurityError("Unexpected error while verifying password.") from exc


def password_needs_rehash(password_hash: str) -> bool:
    """Return True if an existing hash should be upgraded to current parameters."""
    try:
        return bool(_password_hasher.check_needs_rehash(password_hash))
    except Exception as exc:
        raise SecurityError("Failed to inspect password hash parameters.") from exc


def generate_encryption_key() -> str:
    """Generate a URL-safe base64-encoded 32-byte Fernet encryption key."""
    return Fernet.generate_key().decode("ascii")


def encrypt_value(plaintext: str, key: str) -> str:
    """Encrypt a UTF-8 string using Fernet authenticated encryption."""
    try:
        token = Fernet(key.encode("ascii")).encrypt(plaintext.encode("utf-8"))
        return token.decode("ascii")
    except Exception as exc:
        raise SecurityError("Failed to encrypt value.") from exc


def decrypt_value(token: str, key: str) -> str:
    """Decrypt a Fernet token back into a UTF-8 string."""
    try:
        plaintext = Fernet(key.encode("ascii")).decrypt(token.encode("ascii"))
        return plaintext.decode("utf-8")
    except InvalidToken as exc:
        raise SecurityError("Invalid encryption key or corrupted ciphertext.") from exc
    except Exception as exc:
        raise SecurityError("Failed to decrypt value.") from exc


def store_secret(username: str, secret: str, *, service_name: str = APP_IDENTIFIER) -> None:
    """Store a secret in the operating system's credential manager."""
    try:
        keyring.set_password(service_name, username, secret)
    except KeyringError as exc:
        raise SecurityError(f"Failed to store secret in OS keyring for '{username}'.") from exc


def retrieve_secret(username: str, *, service_name: str = APP_IDENTIFIER) -> str | None:
    """Retrieve a secret from the operating system's credential manager."""
    try:
        return keyring.get_password(service_name, username)
    except KeyringError as exc:
        raise SecurityError(f"Failed to retrieve secret from OS keyring for '{username}'.") from exc


def delete_secret(username: str, *, service_name: str = APP_IDENTIFIER) -> None:
    """Delete a secret from the operating system's credential manager."""
    try:
        keyring.delete_password(service_name, username)
    except KeyringError as exc:
        raise SecurityError(f"Failed to delete secret from OS keyring for '{username}'.") from exc

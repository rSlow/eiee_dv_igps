"""Персональные API-токены: генерация и хеширование.

Токен — случайная строка (`secrets.token_urlsafe(32)`). В БД хранится только
sha256-хеш (сравнение по хешу) и префикс для показа пользователю. Медленный
password-хеш не нужен: у токена 256 бит энтропии, перебор невозможен.
"""
import hashlib
import secrets
from collections.abc import Iterable
from datetime import datetime

from .models import ApiToken, Permission

TOKEN_PREFIX_LENGTH = 8


def hash_token(raw: str) -> str:
    """sha256-хеш «сырого» токена в hex-виде."""
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def issue_token(
    *,
    user,
    name: str,
    expires_at: datetime | None = None,
    permissions: Iterable[Permission] = (),
) -> tuple[ApiToken, str]:
    """Создаёт API-токен.

    Возвращает пару (запись, «сырой» токен). Сырой токен показывается
    пользователю один раз — восстановить его из БД нельзя.
    """
    raw = secrets.token_urlsafe(32)
    token = ApiToken.objects.create(
        user=user,
        name=name,
        prefix=raw[:TOKEN_PREFIX_LENGTH],
        key_hash=hash_token(raw),
        expires_at=expires_at,
    )
    if permissions:
        token.permissions.set(permissions)
    return token, raw

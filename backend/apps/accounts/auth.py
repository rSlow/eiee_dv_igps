"""Авторизация API: единый заголовок `Authorization: Bearer <...>`.

Поддерживаются два вида токенов:
- JWT access-токен (веб-интерфейс) — три части через точку;
- персональный API-токен (Excel-макросы, скрипты) — непрозрачная строка.

Оба варианта отдают одного и того же пользователя; при входе по API-токену
дополнительно заполняется `request.api_token` (нужен для сужения прав токена).
"""
from functools import lru_cache

from django.core.cache import cache
from django.utils import timezone
from ninja.errors import AuthenticationError
from ninja.security import HttpBearer
from ninja.throttling import BaseThrottle, SimpleRateThrottle
from ninja_jwt.authentication import JWTBaseAuthentication
from ninja_jwt.exceptions import AuthenticationFailed, TokenError

from .models import ApiToken
from .tokens import hash_token

# Как часто максимум писать в БД дату последнего использования токена (сек).
LAST_USED_UPDATE_INTERVAL = 300


@lru_cache(maxsize=1)
def _jwt() -> JWTBaseAuthentication:
    """Ленивая инициализация: JWTBaseAuthentication берёт get_user_model() в __init__."""
    return JWTBaseAuthentication()


def get_client_ip(request) -> str | None:
    """IP клиента с учётом NINJA_NUM_PROXIES (X-Forwarded-For от nginx)."""
    return BaseThrottle().get_ident(request)


def _authenticate_jwt(request, raw_token: str):
    try:
        validated = _jwt().get_validated_token(raw_token)
        user = _jwt().get_user(validated)
    except (TokenError, AuthenticationFailed):
        raise AuthenticationError() from None

    request.user = user
    return user


def _authenticate_api_token(request, raw_token: str):
    token = (
        ApiToken.objects.select_related("user")
        .filter(key_hash=hash_token(raw_token), revoked_at__isnull=True)
        .first()
    )
    if token is None or not token.is_active:
        raise AuthenticationError()

    _touch_last_used(token, request)
    request.user = token.user
    request.api_token = token
    return token.user


def _touch_last_used(token: ApiToken, request) -> None:
    """Обновляет last_used_at/last_used_ip не чаще раза в LAST_USED_UPDATE_INTERVAL."""
    cache_key = f"accounts:api_token:used:{token.pk}"
    if cache.add(cache_key, 1, LAST_USED_UPDATE_INTERVAL):
        ApiToken.objects.filter(pk=token.pk).update(
            last_used_at=timezone.now(),
            last_used_ip=get_client_ip(request),
        )


class AppAuth(HttpBearer):
    """Принимает JWT или персональный API-токен в заголовке Authorization."""

    def authenticate(self, request, token: str):
        if token.count(".") == 2:
            return _authenticate_jwt(request, token)
        return _authenticate_api_token(request, token)


class LoginRateThrottle(SimpleRateThrottle):
    """Ограничение попыток входа по IP (scope `login` → THROTTLE_LOGIN)."""

    scope = "login"

    def get_cache_key(self, request) -> str:
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}

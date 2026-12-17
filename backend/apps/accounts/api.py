"""Эндпоинты авторизации: вход по JWT, профиль, персональные API-токены."""
import contextlib
from datetime import datetime

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import update_last_login
from django.utils import timezone
from ninja import Router, Schema, Status
from ninja_jwt.exceptions import TokenError
from ninja_jwt.settings import api_settings
from ninja_jwt.tokens import RefreshToken
from pydantic import Field, field_validator

from apps.core.errors import APIError

from .auth import LoginRateThrottle
from .models import ApiToken
from .services import find_user_by_login, get_user_access
from .tokens import issue_token

router = Router(tags=["Авторизация"])


# ---------- схемы ----------


class LoginIn(Schema):
    """Данные для входа: e-mail или телефон и пароль."""

    login: str = Field(
        ..., min_length=1, max_length=150, description="E-mail или телефон (+7XXXXXXXXXX)"
    )
    password: str = Field(..., min_length=1)

    @field_validator("login")
    @classmethod
    def _strip_login(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Укажите e-mail или телефон")
        return value


class TokenPairOut(Schema):
    access: str
    refresh: str


class RefreshIn(Schema):
    refresh: str


class LogoutIn(Schema):
    refresh: str


class OkOut(Schema):
    ok: bool = True


class RoleOut(Schema):
    code: str
    name: str


class PageOut(Schema):
    code: str
    title: str
    path: str
    icon: str
    order: int
    group: str


class MeOut(Schema):
    id: int
    username: str
    full_name: str
    email: str
    phone: str | None = None
    is_superuser: bool
    roles: list[RoleOut]
    permissions: list[str]
    pages: list[PageOut]


class ApiTokenIn(Schema):
    name: str = Field(..., min_length=1, max_length=150)
    expires_at: datetime | None = None

    @field_validator("expires_at")
    @classmethod
    def _require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and timezone.is_naive(value):
            raise ValueError("Нужен часовой пояс: дата в ISO 8601 со смещением")
        return value


class ApiTokenOut(Schema):
    id: int
    name: str
    prefix: str
    created_at: datetime
    expires_at: datetime | None
    last_used_at: datetime | None
    last_used_ip: str | None
    revoked_at: datetime | None


class ApiTokenCreatedOut(ApiTokenOut):
    token: str  # «сырой» токен — показывается один раз при создании


# ---------- вспомогательное ----------


def _issue_pair(user) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def _token_out(token: ApiToken) -> dict:
    return {
        "id": token.pk,
        "name": token.name,
        "prefix": token.prefix,
        "created_at": token.created_at,
        "expires_at": token.expires_at,
        "last_used_at": token.last_used_at,
        "last_used_ip": token.last_used_ip,
        "revoked_at": token.revoked_at,
    }


def _invalid_refresh_error() -> APIError:
    return APIError("invalid_refresh_token", "Токен недействителен или истёк", status_code=401)


def _invalid_credentials_error() -> APIError:
    return APIError(
        "invalid_credentials", "Неверный e-mail, телефон или пароль", status_code=401
    )


# ---------- ручки ----------


@router.post("/login", response=TokenPairOut, auth=None, throttle=LoginRateThrottle())
def login(request, payload: LoginIn):
    """Вход по e-mail или телефону и паролю. Возвращает пару JWT (access + refresh)."""
    user = find_user_by_login(payload.login)
    if user is None:
        # выравниваем время ответа: иначе по скорости видно, есть ли такой e-mail/телефон
        get_user_model()().set_password(payload.password)
        raise _invalid_credentials_error()

    user = authenticate(request, username=user.username, password=payload.password)
    if user is None:
        raise _invalid_credentials_error()

    update_last_login(None, user)
    return _issue_pair(user)


@router.post("/refresh", response=TokenPairOut, auth=None)
def refresh_tokens(request, payload: RefreshIn):
    """Обновление пары токенов. Старый refresh попадает в blacklist (ротация)."""
    try:
        old_refresh = RefreshToken(payload.refresh)
    except TokenError:
        raise _invalid_refresh_error() from None

    user_model = get_user_model()
    user_id = old_refresh.get(api_settings.USER_ID_CLAIM)
    user = user_model.objects.filter(pk=user_id, is_active=True).first()
    if user is None:
        raise _invalid_refresh_error()

    old_refresh.blacklist()
    return _issue_pair(user)


@router.post("/logout", response=OkOut)
def logout(request, payload: LogoutIn):
    """Выход: refresh-токен добавляется в blacklist."""
    # токен уже истёк/отозван — для клиента это не ошибка
    with contextlib.suppress(TokenError):
        RefreshToken(payload.refresh).blacklist()
    return {"ok": True}


@router.get("/me", response=MeOut)
def me(request):
    """Профиль текущего пользователя: роли, права и доступные страницы."""
    user = request.user
    access = get_user_access(user)
    return {
        "id": user.pk,
        "username": user.username,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "is_superuser": user.is_superuser,
        "roles": access["roles"],
        "permissions": access["permissions"],
        "pages": access["pages"],
    }


@router.get("/api-tokens", response=list[ApiTokenOut])
def list_api_tokens(request):
    """Список персональных API-токенов текущего пользователя."""
    tokens = ApiToken.objects.filter(user=request.user).order_by("-created_at")
    return [_token_out(token) for token in tokens]


@router.post("/api-tokens", response={201: ApiTokenCreatedOut})
def create_api_token(request, payload: ApiTokenIn):
    """Создаёт персональный API-токен. Значение токена возвращается один раз."""
    if payload.expires_at is not None and payload.expires_at <= timezone.now():
        raise APIError(
            "validation_error",
            "Срок действия токена должен быть в будущем",
            status_code=422,
            details=[
                {
                    "loc": ["body", "expires_at"],
                    "message": "Дата уже прошла",
                    "type": "value_error",
                }
            ],
        )

    token, raw = issue_token(user=request.user, name=payload.name, expires_at=payload.expires_at)
    return Status(201, {**_token_out(token), "token": raw})


@router.delete("/api-tokens/{token_id}", response=OkOut)
def revoke_api_token(request, token_id: int):
    """Отзыв своего API-токена (мягко: проставляется revoked_at)."""
    token = ApiToken.objects.filter(
        pk=token_id, user=request.user, revoked_at__isnull=True
    ).first()
    if token is None:
        raise APIError("not_found", "Токен не найден", status_code=404)

    token.revoked_at = timezone.now()
    token.save(update_fields=["revoked_at", "updated_at"])
    return {"ok": True}


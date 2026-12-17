"""Сервисы RBAC: синхронизация справочников из кода и расчёт доступов пользователя."""
from dataclasses import dataclass

from django.core.cache import cache

from apps.core.errors import APIError

from .models import Page, Permission, Role, User, UserRole
from .pages import PAGES
from .permissions import PERMISSIONS
from .phone import InvalidPhoneError, normalize_phone

# Ключ «эпохи» RBAC: при любом изменении ролей/прав/страниц увеличивается,
# и все закешированные доступы разом становятся неактуальными.
RBAC_EPOCH_KEY = "accounts:rbac:epoch"
ACCESS_CACHE_TTL = 300


@dataclass(frozen=True)
class SyncResult:
    """Итог синхронизации справочников прав и страниц."""

    permissions_created: int
    permissions_updated: int
    permissions_removed: int
    pages_created: int
    pages_updated: int


def _epoch() -> int:
    epoch = cache.get(RBAC_EPOCH_KEY)
    if epoch is None:
        cache.add(RBAC_EPOCH_KEY, 1, None)
        epoch = cache.get(RBAC_EPOCH_KEY, 1)
    return int(epoch)


def bump_rbac_epoch() -> None:
    """Сбрасывает кеш доступов у всех пользователей."""
    if cache.add(RBAC_EPOCH_KEY, 1, None):
        return
    try:
        cache.incr(RBAC_EPOCH_KEY)
    except ValueError:
        cache.set(RBAC_EPOCH_KEY, 1, None)


def sync_rbac() -> SyncResult:
    """Переносит реестры прав и страниц из кода в БД.

    Права: создаются/обновляются по `PERMISSIONS`, устаревшие (которых нет в
    реестре) удаляются. Страницы: создаются/обновляются по `PAGES`, лишние
    записи не трогаются (`is_active` и добавленные из админки страницы сохраняются).
    """
    permissions_created = permissions_updated = 0
    for index, definition in enumerate(PERMISSIONS):
        _, created = Permission.objects.update_or_create(
            code=definition.code,
            defaults={"name": definition.name, "group": definition.group, "order": index},
        )
        if created:
            permissions_created += 1
        else:
            permissions_updated += 1

    stale = Permission.objects.exclude(code__in=[d.code for d in PERMISSIONS])
    permissions_removed = stale.count()
    stale.delete()

    pages_created = pages_updated = 0
    for definition in PAGES:
        _, created = Page.objects.update_or_create(
            code=definition.code,
            defaults={
                "title": definition.title,
                "path": definition.path,
                "icon": definition.icon,
                "group": definition.group,
                "order": definition.order,
            },
        )
        if created:
            pages_created += 1
        else:
            pages_updated += 1

    if permissions_created or permissions_updated or permissions_removed or pages_created:
        bump_rbac_epoch()

    return SyncResult(
        permissions_created=permissions_created,
        permissions_updated=permissions_updated,
        permissions_removed=permissions_removed,
        pages_created=pages_created,
        pages_updated=pages_updated,
    )


def _build_user_access(user) -> dict:
    """Считает роли/права/страницы пользователя с учётом иерархии ролей."""
    roles = list(Role.objects.only("id", "code", "name", "parent_id"))
    roles_by_id = {role.pk: role for role in roles}

    # прямо назначенные роли + все их предки по цепочке parent
    chain: set[int] = set()
    stack = list(UserRole.objects.filter(user=user).values_list("role_id", flat=True))
    while stack:
        role_id = stack.pop()
        if role_id in chain or role_id not in roles_by_id:
            continue
        chain.add(role_id)
        parent_id = roles_by_id[role_id].parent_id
        if parent_id is not None:
            stack.append(parent_id)

    role_list = sorted(
        (
            {"code": roles_by_id[role_id].code, "name": roles_by_id[role_id].name}
            for role_id in chain
        ),
        key=lambda role: role["code"],
    )

    if user.is_superuser:
        permission_codes = sorted(definition.code for definition in PERMISSIONS)
        pages_queryset = Page.objects.filter(is_active=True)
    else:
        permission_codes = sorted(
            set(
                Permission.objects.filter(roles__id__in=chain).values_list("code", flat=True)
            )
        )
        pages_queryset = Page.objects.filter(is_active=True, roles__id__in=chain)

    pages = list(
        pages_queryset.distinct()
        .order_by("order", "code")
        .values("code", "title", "path", "icon", "group", "order")
    )
    return {"roles": role_list, "permissions": permission_codes, "pages": pages}


def get_user_access(user) -> dict:
    """Роли, права и страницы пользователя (кешируются до изменения RBAC)."""
    key = f"accounts:rbac:access:{_epoch()}:{user.pk}"
    data = cache.get(key)
    if data is None:
        data = _build_user_access(user)
        cache.set(key, data, ACCESS_CACHE_TTL)
    return data


def get_request_permissions(request) -> set[str]:
    """Права запроса: права пользователя, суженные правами API-токена (если заданы)."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return set()

    permissions = set(get_user_access(user)["permissions"])

    api_token = getattr(request, "api_token", None)
    if api_token is not None:
        token_scope = set(api_token.permissions.values_list("code", flat=True))
        if token_scope:
            permissions &= token_scope

    return permissions


def require_permission(request, code: str) -> None:
    """Проверяет наличие права у запроса, иначе — 403 в едином формате ошибок."""
    if code not in get_request_permissions(request):
        raise APIError("permission_denied", "Недостаточно прав", status_code=403)


def find_user_by_login(identifier: str) -> User | None:
    """Пользователь по e-mail или телефону (логин для входа не используется).

    Возвращает None, если идентификатор не похож ни на e-mail, ни на телефон
    или не найден.
    """
    identifier = (identifier or "").strip()
    if not identifier:
        return None

    if "@" in identifier:
        return User.objects.filter(email__iexact=identifier).first()

    try:
        phone = normalize_phone(identifier)
    except InvalidPhoneError:
        return None
    return User.objects.filter(phone=phone).first()

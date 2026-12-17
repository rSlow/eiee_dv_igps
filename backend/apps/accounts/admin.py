"""Админка учётных записей: пользователи, роли, права, страницы, API-токены."""
import contextlib

from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from ninja_jwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from .models import ApiToken, Page, Permission, Role, User, UserRole

# Django-группы не используем: роли и права — в моделях Role/Permission.
admin.site.unregister(Group)

# Технические таблицы библиотеки JWT (Outstanding/Blacklisted tokens) в админке
# не нужны: blacklist пополняется автоматически при logout и ротации refresh.
# Убираем их — подписи у них английские, а руками с ними ничего не делают.
for _technical_model in (BlacklistedToken, OutstandingToken):
    with contextlib.suppress(NotRegistered):
        admin.site.unregister(_technical_model)


class UserRoleInline(admin.TabularInline):
    model = UserRole
    extra = 0
    autocomplete_fields = ("role",)


def _user_fieldsets() -> tuple:
    """fieldsets стандартного UserAdmin, где отчество стоит в одном блоке с ФИО.

    Порядок полей — «Фамилия, Имя, Отчество, e-mail, телефон» (как принято в
    русских документах); телефон — рядом с e-mail, по обоим можно войти.
    """
    result = []
    for title, options in BaseUserAdmin.fieldsets:
        fields = list(options.get("fields", ()))
        if "email" in fields:
            fields.insert(fields.index("email") + 1, "phone")
        if "first_name" in fields and "last_name" in fields:
            rest = [field for field in fields if field not in ("first_name", "last_name")]
            fields = ["last_name", "first_name", "patronymic", *rest]
        result.append((title, {**options, "fields": tuple(fields)}))
    return tuple(result)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = _user_fieldsets()
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "email", "phone", "password1", "password2"),
            },
        ),
    )
    list_display = (
        "username",
        "last_name",
        "first_name",
        "patronymic",
        "email",
        "phone",
        "is_staff",
        "is_active",
    )
    search_fields = ("username", "last_name", "first_name", "patronymic", "email", "phone")
    inlines = (UserRoleInline,)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "parent")
    search_fields = ("name", "code")
    filter_horizontal = ("permissions", "pages")


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "group", "order")
    list_filter = ("group",)
    search_fields = ("code", "name")

    def has_add_permission(self, request) -> bool:
        # Справочник прав задаётся в коде (apps/accounts/permissions.py)
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "path", "group", "order", "is_active")
    list_filter = ("is_active", "group")
    search_fields = ("code", "title", "path", "group")


@admin.register(ApiToken)
class ApiTokenAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "prefix", "expires_at", "last_used_at", "revoked_at")
    list_filter = ("revoked_at",)
    search_fields = ("name", "prefix", "user__username")
    readonly_fields = ("user", "name", "prefix", "key_hash", "expires_at", "last_used_at",
                       "last_used_ip", "revoked_at")
    filter_horizontal = ("permissions",)

    def has_add_permission(self, request) -> bool:
        # Токены создаёт сам пользователь (сырой токен показывается один раз)
        return False

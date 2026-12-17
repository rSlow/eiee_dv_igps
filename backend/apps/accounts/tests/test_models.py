"""Тесты моделей и расчёта доступов (apps.accounts)."""
from datetime import timedelta

from django.utils import timezone

from apps.accounts.models import UserRole
from apps.accounts.pages import PAGES
from apps.accounts.permissions import PERMISSIONS
from apps.accounts.services import get_user_access, sync_rbac
from apps.accounts.tokens import issue_token

from .factories import PageFactory, PermissionFactory, RoleFactory, UserFactory


def test_full_name_joins_parts(db):
    user = UserFactory(last_name="Иванов", first_name="Иван", patronymic="Иванович")

    assert user.full_name == "Иванов Иван Иванович"
    assert user.get_full_name() == "Иванов Иван Иванович"


def test_full_name_skips_empty_parts(db):
    user = UserFactory(last_name="Петров", first_name="Пётр", patronymic="")

    assert user.full_name == "Петров Пётр"


def test_role_inherits_permissions_and_pages_from_parent(db):
    parent = RoleFactory(code="parent")
    child = RoleFactory(code="child", parent=parent)

    parent_permission = PermissionFactory(code="parent.perm")
    parent_page = PageFactory(code="parent_page")
    parent.permissions.add(parent_permission)
    parent.pages.add(parent_page)

    child_permission = PermissionFactory(code="child.perm")
    child_page = PageFactory(code="child_page")
    child.permissions.add(child_permission)
    child.pages.add(child_page)

    user = UserFactory()
    UserRole.objects.create(user=user, role=child)

    access = get_user_access(user)

    assert access["permissions"] == ["child.perm", "parent.perm"]
    assert {page["code"] for page in access["pages"]} == {"child_page", "parent_page"}
    assert {role["code"] for role in access["roles"]} == {"parent", "child"}


def test_access_is_recalculated_after_role_change(db):
    role = RoleFactory()
    user = UserFactory()
    UserRole.objects.create(user=user, role=role)

    assert get_user_access(user)["permissions"] == []

    permission = PermissionFactory(code="fresh.perm")
    role.permissions.add(permission)

    assert get_user_access(user)["permissions"] == ["fresh.perm"]


def test_access_is_recalculated_after_role_removed(db):
    role = RoleFactory()
    user = UserFactory()
    assignment = UserRole.objects.create(user=user, role=role)
    assert get_user_access(user)["roles"] == [{"code": role.code, "name": role.name}]

    assignment.delete()

    assert get_user_access(user)["roles"] == []


def test_superuser_gets_all_registry_permissions_and_pages(db):
    sync_rbac()
    superuser = UserFactory(is_superuser=True, is_staff=True)

    access = get_user_access(superuser)

    assert access["permissions"] == sorted(definition.code for definition in PERMISSIONS)
    page_codes = {page["code"] for page in access["pages"]}
    assert {definition.code for definition in PAGES} <= page_codes


def test_api_token_is_active_flags(db):
    user = UserFactory()
    token, raw = issue_token(user=user, name="Excel")

    assert token.is_active
    assert token.key_hash != raw
    assert raw.startswith(token.prefix)

    token.revoked_at = timezone.now()
    assert not token.is_active

    token.revoked_at = None
    token.expires_at = timezone.now() - timedelta(minutes=1)
    assert not token.is_active

    token.expires_at = None
    user.is_active = False
    user.save(update_fields=["is_active"])
    assert not token.is_active

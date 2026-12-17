"""Тесты моделей и расчёта доступов (apps.accounts)."""
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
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


def test_email_is_lowercased_and_stripped(db):
    user = UserFactory(email="  Ivan.Petrov@Example.COM ")

    user.refresh_from_db()
    assert user.email == "ivan.petrov@example.com"


def test_email_is_required(db):
    user = UserFactory.build(email="")

    with pytest.raises(ValidationError) as exc_info:
        user.full_clean()

    assert "email" in exc_info.value.message_dict


def test_email_is_unique_case_insensitive(db):
    UserFactory(email="dup@example.com")

    with pytest.raises(IntegrityError), transaction.atomic():
        UserFactory(email="DUP@example.com")


def test_phone_is_normalized_on_save(db):
    user = UserFactory(phone="8 (999) 123-45-67")

    user.refresh_from_db()
    assert user.phone == "+79991234567"


def test_empty_phone_is_stored_as_null(db):
    user = UserFactory(phone="")

    user.refresh_from_db()
    assert user.phone is None


def test_phone_is_unique(db):
    UserFactory(phone="+79990000001")

    with pytest.raises(IntegrityError), transaction.atomic():
        UserFactory(phone="8 999 000-00-01")


def test_users_without_phone_do_not_conflict(db):
    first = UserFactory()
    second = UserFactory()

    assert first.phone is None
    assert second.phone is None


def test_invalid_phone_fails_validation(db):
    user = UserFactory.build(phone="not-a-phone")

    with pytest.raises(ValidationError) as exc_info:
        user.full_clean()

    assert "phone" in exc_info.value.message_dict


def test_phone_validation_normalizes_value(db):
    user = UserFactory.build(phone="8 (999) 123-45-67")

    user.full_clean()

    assert user.phone == "+79991234567"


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

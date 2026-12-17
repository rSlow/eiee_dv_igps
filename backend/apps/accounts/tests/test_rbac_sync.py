"""Тесты синхронизации справочников прав и страниц из кода в БД."""
import pytest
from django.core.management import call_command

from apps.accounts.models import Page, Permission
from apps.accounts.pages import PAGES, PERSONNEL_GROUP, Pages
from apps.accounts.permissions import PERMISSIONS
from apps.accounts.services import sync_rbac

from .factories import PermissionFactory


@pytest.mark.django_db
def test_sync_creates_registry_entries():
    result = sync_rbac()

    assert result.permissions_created == len(PERMISSIONS)
    assert result.pages_created == len(PAGES)
    assert set(Permission.objects.values_list("code", flat=True)) == {
        definition.code for definition in PERMISSIONS
    }
    assert {definition.code for definition in PAGES} <= set(
        Page.objects.values_list("code", flat=True)
    )


@pytest.mark.django_db
def test_sync_pages_include_menu_group():
    sync_rbac()

    cadets = Page.objects.get(code=Pages.PERSONNEL_CADETS)
    assert cadets.group == PERSONNEL_GROUP
    assert cadets.path == "/personnel/cadets"
    assert Page.objects.get(code=Pages.PERSONNEL_EMPLOYEES).group == PERSONNEL_GROUP
    assert Page.objects.get(code=Pages.PERSONNEL_WORKERS).group == PERSONNEL_GROUP
    # страницы верхнего уровня — без группы
    assert Page.objects.get(code=Pages.PROFILE).group == ""


@pytest.mark.django_db
def test_sync_is_idempotent():
    sync_rbac()
    result = sync_rbac()

    assert result.permissions_created == 0
    assert result.permissions_updated == len(PERMISSIONS)
    assert result.pages_created == 0
    assert result.pages_updated == len(PAGES)


@pytest.mark.django_db
def test_sync_removes_stale_permissions():
    PermissionFactory(code="stale.permission")

    result = sync_rbac()

    assert result.permissions_removed == 1
    assert not Permission.objects.filter(code="stale.permission").exists()


@pytest.mark.django_db
def test_sync_keeps_custom_pages_and_is_active_flag():
    sync_rbac()
    Page.objects.create(code="custom_page", title="Своя", path="/custom")
    Page.objects.filter(code="tests").update(is_active=False)

    sync_rbac()

    assert Page.objects.filter(code="custom_page").exists()
    assert not Page.objects.get(code="tests").is_active


@pytest.mark.django_db
def test_sync_rbac_command():
    call_command("sync_rbac")

    assert Permission.objects.count() == len(PERMISSIONS)

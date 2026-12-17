"""Тесты персональных API-токенов: выпуск, использование, отзыв, сужение прав."""
from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.utils import timezone

from apps.accounts.models import UserRole
from apps.accounts.permissions import Perm
from apps.accounts.services import get_request_permissions, require_permission
from apps.accounts.tokens import issue_token
from apps.core.errors import APIError

from .factories import PermissionFactory, RoleFactory, UserFactory


def _bearer(raw: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {raw}"}


@pytest.mark.django_db
def test_create_token_returns_secret_once(client, user, login):
    headers = login(user)

    response = client.post(
        "/api/auth/api-tokens",
        data={"name": "Excel: отчёт по строевкам"},
        content_type="application/json",
        headers=headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Excel: отчёт по строевкам"
    assert body["token"].startswith(body["prefix"])

    listed = client.get("/api/auth/api-tokens", headers=headers)
    assert listed.status_code == 200
    items = listed.json()
    assert len(items) == 1
    assert "token" not in items[0]
    assert "key_hash" not in items[0]


@pytest.mark.django_db
def test_create_token_with_past_expiry_rejected(client, user, login):
    headers = login(user)
    expires_at = (timezone.now() - timedelta(hours=1)).isoformat()

    response = client.post(
        "/api/auth/api-tokens",
        data={"name": "old", "expires_at": expires_at},
        content_type="application/json",
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"


@pytest.mark.django_db
def test_create_token_with_naive_datetime_rejected(client, user, login):
    headers = login(user)

    response = client.post(
        "/api/auth/api-tokens",
        data={"name": "naive", "expires_at": "2030-01-01T00:00:00"},
        content_type="application/json",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.django_db
def test_token_authorizes_requests(client, user):
    _, raw = issue_token(user=user, name="Excel")

    response = client.get("/api/auth/me", headers=_bearer(raw))

    assert response.status_code == 200
    assert response.json()["username"] == user.username


@pytest.mark.django_db
def test_unknown_token_rejected(client):
    response = client.get("/api/auth/me", headers=_bearer("some-opaque-token"))

    assert response.status_code == 401
    assert response.json()["code"] == "authentication_error"


@pytest.mark.django_db
def test_revoked_token_rejected(client, user):
    token, raw = issue_token(user=user, name="Excel")
    token.revoked_at = timezone.now()
    token.save(update_fields=["revoked_at"])

    response = client.get("/api/auth/me", headers=_bearer(raw))

    assert response.status_code == 401


@pytest.mark.django_db
def test_expired_token_rejected(client, user):
    _, raw = issue_token(
        user=user, name="Excel", expires_at=timezone.now() - timedelta(minutes=1)
    )

    response = client.get("/api/auth/me", headers=_bearer(raw))

    assert response.status_code == 401


@pytest.mark.django_db
def test_token_of_inactive_user_rejected(client, user):
    _, raw = issue_token(user=user, name="Excel")
    user.is_active = False
    user.save(update_fields=["is_active"])

    response = client.get("/api/auth/me", headers=_bearer(raw))

    assert response.status_code == 401


@pytest.mark.django_db
def test_token_last_used_is_recorded(client, user):
    token, raw = issue_token(user=user, name="Excel")
    assert token.last_used_at is None

    client.get("/api/auth/me", headers=_bearer(raw))

    token.refresh_from_db()
    assert token.last_used_at is not None
    assert token.last_used_ip == "127.0.0.1"


@pytest.mark.django_db
def test_revoke_token_endpoint(client, user, login):
    headers = login(user)
    token, raw = issue_token(user=user, name="Excel")

    response = client.delete(f"/api/auth/api-tokens/{token.pk}", headers=headers)

    assert response.status_code == 200
    assert response.json() == {"ok": True}
    token.refresh_from_db()
    assert token.revoked_at is not None
    # отозванный токен больше не работает
    assert client.get("/api/auth/me", headers=_bearer(raw)).status_code == 401

    # повторный отзыв — 404
    again = client.delete(f"/api/auth/api-tokens/{token.pk}", headers=headers)
    assert again.status_code == 404
    assert again.json()["code"] == "not_found"


@pytest.mark.django_db
def test_user_cannot_revoke_foreign_token(client, login):
    owner = UserFactory()
    stranger = UserFactory()
    headers = login(stranger)
    token, _ = issue_token(user=owner, name="Excel")

    response = client.delete(f"/api/auth/api-tokens/{token.pk}", headers=headers)

    assert response.status_code == 404


@pytest.mark.django_db
def test_token_scope_narrows_user_permissions(db):
    user = UserFactory()
    role = RoleFactory(code="operator")
    allowed = PermissionFactory(code="stroevki.create")
    denied = PermissionFactory(code="stroevki.export_all")
    role.permissions.add(allowed, denied)
    UserRole.objects.create(user=user, role=role)

    token, _ = issue_token(user=user, name="Excel")
    token.permissions.add(allowed)

    request = SimpleNamespace(user=user, api_token=token)

    assert get_request_permissions(request) == {"stroevki.create"}


@pytest.mark.django_db
def test_token_without_scope_keeps_all_user_permissions(db):
    user = UserFactory()
    role = RoleFactory(code="operator")
    permission = PermissionFactory(code="stroevki.create")
    role.permissions.add(permission)
    UserRole.objects.create(user=user, role=role)

    token, _ = issue_token(user=user, name="Excel")
    request = SimpleNamespace(user=user, api_token=token)

    assert get_request_permissions(request) == {"stroevki.create"}


@pytest.mark.django_db
def test_require_permission_raises_403(db):
    user = UserFactory()
    request = SimpleNamespace(user=user, api_token=None)

    with pytest.raises(APIError) as exc_info:
        require_permission(request, Perm.STROEVKI_EXPORT_ALL)

    assert exc_info.value.status_code == 403
    assert exc_info.value.code == "permission_denied"


"""Тесты JWT-авторизации: логин, refresh, logout, /me (интеграционные, через HTTP)."""
import pytest
from django.conf import settings

from apps.accounts.models import Page, Permission, UserRole
from apps.accounts.pages import PERSONNEL_GROUP, Pages
from apps.accounts.permissions import Perm
from apps.accounts.services import sync_rbac

from .factories import DEFAULT_PASSWORD, RoleFactory, UserFactory

LOGIN_URL = "/api/auth/login"


def _login_payload(user, password=DEFAULT_PASSWORD):
    return {"login": user.email, "password": password}


@pytest.mark.django_db
def test_login_returns_token_pair(client, user):
    response = client.post(
        LOGIN_URL, data=_login_payload(user), content_type="application/json"
    )

    assert response.status_code == 200
    assert set(response.json()) == {"access", "refresh"}


@pytest.mark.django_db
def test_login_updates_last_login(client, user):
    assert user.last_login is None

    client.post(LOGIN_URL, data=_login_payload(user), content_type="application/json")

    user.refresh_from_db()
    assert user.last_login is not None


@pytest.mark.django_db
def test_login_wrong_password_returns_unified_error(client, user):
    response = client.post(
        LOGIN_URL,
        data=_login_payload(user, "wrong-password"),
        content_type="application/json",
    )

    assert response.status_code == 401
    body = response.json()
    assert set(body) == {"code", "message", "details"}
    assert body["code"] == "invalid_credentials"
    assert body["message"]


@pytest.mark.django_db
def test_login_inactive_user_rejected(client, user):
    user.is_active = False
    user.save(update_fields=["is_active"])

    response = client.post(
        LOGIN_URL, data=_login_payload(user), content_type="application/json"
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"


@pytest.mark.django_db
def test_login_by_email_ignores_case_and_spaces(client, user):
    response = client.post(
        LOGIN_URL,
        data={"login": f"  {user.email.upper()}  ", "password": DEFAULT_PASSWORD},
        content_type="application/json",
    )

    assert response.status_code == 200
    assert set(response.json()) == {"access", "refresh"}


@pytest.mark.django_db
@pytest.mark.parametrize("phone_input", ["+7 (999) 123-45-67", "8 999 123 45 67", "9991234567"])
def test_login_by_phone_in_any_format(client, phone_input):
    user = UserFactory(phone="+79991234567")

    response = client.post(
        LOGIN_URL,
        data={"login": phone_input, "password": DEFAULT_PASSWORD},
        content_type="application/json",
    )

    assert response.status_code == 200
    assert set(response.json()) == {"access", "refresh"}
    assert user.phone == "+79991234567"


@pytest.mark.django_db
def test_login_by_username_is_not_allowed(client, user):
    response = client.post(
        LOGIN_URL,
        data={"login": user.username, "password": DEFAULT_PASSWORD},
        content_type="application/json",
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "identifier", ["nobody@example.com", "not-a-phone", "+70000000000", "12345"]
)
def test_login_unknown_identifier_returns_unified_error(client, identifier):
    response = client.post(
        LOGIN_URL,
        data={"login": identifier, "password": "whatever"},
        content_type="application/json",
    )

    assert response.status_code == 401
    body = response.json()
    assert set(body) == {"code", "message", "details"}
    assert body["code"] == "invalid_credentials"


@pytest.mark.django_db
def test_login_wrong_password_for_phone(client):
    UserFactory(phone="+79991234567")

    response = client.post(
        LOGIN_URL,
        data={"login": "+7 (999) 123-45-67", "password": "wrong-password"},
        content_type="application/json",
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"


@pytest.mark.django_db
def test_login_is_rate_limited(client, user):
    allowed_attempts = int(settings.NINJA_DEFAULT_THROTTLE_RATES["login"].split("/")[0])
    payload = _login_payload(user, "wrong-password")

    for _ in range(allowed_attempts):
        response = client.post(LOGIN_URL, data=payload, content_type="application/json")
        assert response.status_code == 401

    response = client.post(LOGIN_URL, data=payload, content_type="application/json")

    assert response.status_code == 429
    assert response.json()["code"] == "throttled"


@pytest.mark.django_db
def test_me_requires_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["code"] == "authentication_error"


@pytest.mark.django_db
def test_me_with_garbage_jwt_rejected(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer aaa.bbb.ccc"})

    assert response.status_code == 401


@pytest.mark.django_db
def test_me_returns_roles_permissions_and_pages(client, user, login):
    sync_rbac()
    role = RoleFactory(code="teacher")
    role.permissions.add(Permission.objects.get(code=Perm.STROEVKI_CREATE))
    role.pages.add(Page.objects.get(code=Pages.STROEVKI))
    UserRole.objects.create(user=user, role=role)

    response = client.get("/api/auth/me", headers=login(user))

    assert response.status_code == 200
    body = response.json()
    assert body["username"] == user.username
    assert body["full_name"] == user.full_name
    assert body["roles"] == [{"code": "teacher", "name": role.name}]
    assert body["permissions"] == [Perm.STROEVKI_CREATE]
    assert [page["code"] for page in body["pages"]] == [Pages.STROEVKI]


@pytest.mark.django_db
def test_me_pages_include_menu_group(client, user, login):
    sync_rbac()
    role = RoleFactory(code="personnel_viewer")
    role.pages.add(Page.objects.get(code=Pages.PERSONNEL_CADETS))
    UserRole.objects.create(user=user, role=role)

    response = client.get("/api/auth/me", headers=login(user))

    assert response.status_code == 200
    assert response.json()["pages"] == [
        {
            "code": Pages.PERSONNEL_CADETS,
            "title": "Курсанты",
            "path": "/personnel/cadets",
            "icon": "users",
            "order": 21,
            "group": PERSONNEL_GROUP,
        }
    ]


@pytest.mark.django_db
def test_me_returns_phone(client, login):
    user = UserFactory(phone="8 999 123-45-67")

    response = client.get("/api/auth/me", headers=login(user))

    assert response.status_code == 200
    assert response.json()["phone"] == "+79991234567"


@pytest.mark.django_db
def test_me_for_user_without_roles(client, login):
    user = UserFactory()

    response = client.get("/api/auth/me", headers=login(user))

    assert response.status_code == 200
    body = response.json()
    assert body["roles"] == []
    assert body["permissions"] == []
    assert body["pages"] == []


@pytest.mark.django_db
def test_refresh_rotates_tokens_and_blacklists_old(client, user):
    login_response = client.post(
        LOGIN_URL, data=_login_payload(user), content_type="application/json"
    )
    old_refresh = login_response.json()["refresh"]

    response = client.post(
        "/api/auth/refresh", data={"refresh": old_refresh}, content_type="application/json"
    )

    assert response.status_code == 200
    new_pair = response.json()
    assert new_pair["refresh"] != old_refresh

    # старый refresh уже в blacklist
    again = client.post(
        "/api/auth/refresh", data={"refresh": old_refresh}, content_type="application/json"
    )
    assert again.status_code == 401
    assert again.json()["code"] == "invalid_refresh_token"

    # новый access работает
    me = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {new_pair['access']}"}
    )
    assert me.status_code == 200


@pytest.mark.django_db
def test_refresh_with_garbage_token(client):
    response = client.post(
        "/api/auth/refresh", data={"refresh": "not-a-token"}, content_type="application/json"
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_refresh_token"


@pytest.mark.django_db
def test_logout_blacklists_refresh(client, user, login):
    headers = login(user)
    login_response = client.post(
        LOGIN_URL, data=_login_payload(user), content_type="application/json"
    )
    refresh = login_response.json()["refresh"]

    response = client.post(
        "/api/auth/logout",
        data={"refresh": refresh},
        content_type="application/json",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}

    after = client.post(
        "/api/auth/refresh", data={"refresh": refresh}, content_type="application/json"
    )
    assert after.status_code == 401

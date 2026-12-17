"""Тесты админки пользователей: телефон рядом с e-mail, форма добавления."""
import pytest

from .factories import DEFAULT_PASSWORD, UserFactory


@pytest.fixture
def admin_client_logged(client, db):
    """Клиент, залогиненный в админку суперпользователем."""
    admin = UserFactory(is_superuser=True, is_staff=True)
    client.force_login(admin)
    return client


def test_admin_user_change_page_shows_phone(admin_client_logged):
    user = UserFactory(phone="8 999 123-45-67")

    response = admin_client_logged.get(f"/admin/accounts/user/{user.pk}/change/")

    assert response.status_code == 200
    form = response.context["adminform"].form
    fields = list(form.fields)
    assert "phone" in fields
    assert fields.index("phone") == fields.index("email") + 1
    assert form["phone"].value() == "+79991234567"


def test_admin_user_add_form_renders_email_and_phone(admin_client_logged):
    response = admin_client_logged.get("/admin/accounts/user/add/")

    assert response.status_code == 200
    form = response.context["adminform"].form
    assert "email" in form.fields
    assert "phone" in form.fields


def test_admin_user_add_requires_email(admin_client_logged):
    response = admin_client_logged.post(
        "/admin/accounts/user/add/",
        data={
            "username": "newbie",
            "email": "",
            "phone": "",
            "password1": DEFAULT_PASSWORD,
            "password2": DEFAULT_PASSWORD,
        },
    )

    # форма с ошибкой валидации (200), а не редирект на список пользователей
    assert response.status_code == 200
    assert "email" in response.context["adminform"].form.errors

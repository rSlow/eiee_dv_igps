"""Фикстуры тестов приложения personnel."""
import pytest

from apps.accounts.tests.factories import DEFAULT_PASSWORD, UserFactory


@pytest.fixture
def auth_headers(client, db):
    """Фабрика заголовков Authorization: вход через API под данным пользователем."""

    def _login(user, password=DEFAULT_PASSWORD):
        response = client.post(
            "/api/auth/login",
            data={"login": user.email, "password": password},
            content_type="application/json",
        )
        assert response.status_code == 200, response.content
        return {"Authorization": f"Bearer {response.json()['access']}"}

    return _login


@pytest.fixture
def admin_headers(auth_headers):
    """Заголовки суперпользователя: получает все права реестра (включая personnel.view)."""
    return auth_headers(UserFactory(is_superuser=True))

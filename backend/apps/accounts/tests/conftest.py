"""Фикстуры тестов приложения accounts."""
import pytest

from .factories import DEFAULT_PASSWORD, UserFactory


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def login(client):
    """Логинит пользователя через API и возвращает заголовок Authorization."""

    def _login(user, password=DEFAULT_PASSWORD):
        response = client.post(
            "/api/auth/login",
            data={"username": user.username, "password": password},
            content_type="application/json",
        )
        assert response.status_code == 200, response.content
        return {"Authorization": f"Bearer {response.json()['access']}"}

    return _login

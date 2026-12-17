"""Тесты management-команды выпуска персонального API-токена."""
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.accounts.models import ApiToken

from .factories import PermissionFactory, UserFactory


@pytest.mark.django_db
def test_issue_api_token_command_prints_raw_token(client):
    user = UserFactory(username="admin_user")
    out = StringIO()

    call_command("issue_api_token", "admin_user", "--name", "Excel", stdout=out)

    token = ApiToken.objects.get(user=user)
    assert token.name == "Excel"
    raw = out.getvalue().strip().splitlines()[-1].split(": ", 1)[1]
    assert token.prefix == raw[:8]

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {raw}"})
    assert response.status_code == 200


@pytest.mark.django_db
def test_issue_api_token_command_with_days_and_permissions():
    user = UserFactory()
    PermissionFactory(code="stroevki.create")

    call_command(
        "issue_api_token",
        user.username,
        "--days",
        "7",
        "--permission",
        "stroevki.create",
        stdout=StringIO(),
    )

    token = ApiToken.objects.get(user=user)
    assert token.expires_at is not None
    assert token.permissions.filter(code="stroevki.create").exists()


@pytest.mark.django_db
def test_issue_api_token_command_unknown_user():
    with pytest.raises(CommandError):
        call_command("issue_api_token", "nobody", stdout=StringIO())


@pytest.mark.django_db
def test_issue_api_token_command_unknown_permission():
    user = UserFactory()

    with pytest.raises(CommandError):
        call_command(
            "issue_api_token", user.username, "--permission", "nope.nope", stdout=StringIO()
        )

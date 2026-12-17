"""Выпуск персонального API-токена из консоли (для себя или другого пользователя).

Пример::

    python manage.py issue_api_token admin --name "Excel: отчёты"
    python manage.py issue_api_token admin --name "Скрипт" --days 90
    python manage.py issue_api_token admin --name "Только чтение строевок" \\
        --permission stroevki.export_all

Значение токена печатается один раз — в БД хранится только его хеш.
"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.accounts.models import Permission
from apps.accounts.tokens import issue_token


class Command(BaseCommand):
    help = "Выпускает персональный API-токен и печатает его значение (один раз)."

    def add_arguments(self, parser):
        parser.add_argument("username", help="Логин пользователя, которому выпускается токен")
        parser.add_argument("--name", default="CLI", help="Название токена (по умолчанию CLI)")
        parser.add_argument(
            "--days",
            type=int,
            default=None,
            help="Срок действия в днях (по умолчанию токен бессрочный)",
        )
        parser.add_argument(
            "--permission",
            action="append",
            default=[],
            help="Ограничить токен правом по коду (можно указывать несколько раз)",
        )

    def handle(self, *args, **options):
        username = options["username"]
        user = get_user_model().objects.filter(username=username).first()
        if user is None:
            raise CommandError(f"Пользователь {username!r} не найден")

        expires_at = None
        if options["days"] is not None:
            expires_at = timezone.now() + timedelta(days=options["days"])

        codes = options["permission"]
        permissions = []
        if codes:
            permissions = list(Permission.objects.filter(code__in=codes))
            found = {permission.code for permission in permissions}
            missing = [code for code in codes if code not in found]
            if missing:
                raise CommandError(
                    f"Неизвестные коды прав: {', '.join(missing)} "
                    "(справочник прав синхронизируется командой sync_rbac)"
                )

        token, raw = issue_token(
            user=user, name=options["name"], expires_at=expires_at, permissions=permissions
        )

        self.stdout.write(self.style.SUCCESS("Токен выпущен."))
        self.stdout.write(f"Пользователь: {user}")
        self.stdout.write(f"Название: {token.name}")
        self.stdout.write(
            f"Действует до: {token.expires_at or 'бессрочно'}"
            + (f" (права: {', '.join(codes)})" if codes else "")
        )
        self.stdout.write(f"Токен (показывается один раз): {raw}")

"""Синхронизация справочников прав и страниц из кода в БД."""
from django.core.management.base import BaseCommand

from apps.accounts.services import sync_rbac


class Command(BaseCommand):
    help = (
        "Переносит реестры прав (apps/accounts/permissions.py) и страниц "
        "(apps/accounts/pages.py) в БД. Запускать после деплоя/миграций."
    )

    def handle(self, *args, **options):
        result = sync_rbac()
        self.stdout.write(
            self.style.SUCCESS(
                f"Права: новых {result.permissions_created}, "
                f"обновлено {result.permissions_updated}, "
                f"удалено {result.permissions_removed}; "
                f"страницы: новых {result.pages_created}, "
                f"обновлено {result.pages_updated}"
            )
        )

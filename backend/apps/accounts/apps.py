from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Учётные записи, роли и права, API-токены."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    verbose_name = "Учётные записи"

    def ready(self) -> None:
        from . import signals  # noqa: F401  (регистрация обработчиков)

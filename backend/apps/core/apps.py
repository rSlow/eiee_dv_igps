from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Общие для всех приложений вещи: миксины, ошибки, пагинация, экспорт."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Ядро"

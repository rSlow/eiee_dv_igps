from django.apps import AppConfig


class PersonnelConfig(AppConfig):
    """Личный состав: курсанты, сотрудники, работники, подразделения, группы."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.personnel"
    verbose_name = "Личный состав"

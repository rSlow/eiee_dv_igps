"""Модели личного состава: курсанты, сотрудники, работники, подразделения, группы.

Структура зафиксирована в docs/architecture.md §5 и docs/backlog.md
(решения 17.12.2026):
- три категории — отдельные таблицы `Cadet`, `Employee`, `Worker`;
- общие поля — абстрактный миксин `PersonBase`: ФИО одной строкой и дата
  рождения обязательны, остальные поля необязательны;
- звание / личный номер / номер удостоверения — миксин `UniformedPerson`
  (только курсанты и сотрудники, работникам не нужен);
- звание — фиксированный список choices (`Rank`), а не справочник в БД;
- уникальность личного номера, телефона, СНИЛС, ИНН не требуется;
- перевод между категориями не отражается — это отдельные записи.

`Group` относится к курсу 1–4: курс курсанта — это `cadet.group.course`.
Учётная запись (`accounts.User`) и человек — разные сущности, связь —
необязательный `OneToOne` (у большинства людей учётной записи может не быть).
"""
from django.conf import settings
from django.contrib.postgres.indexes import GinIndex
from django.db import models

from apps.core.models import TimestampedModel


class Gender(models.TextChoices):
    """Пол."""

    MALE = "male", "Мужской"
    FEMALE = "female", "Женский"


class Rank(models.TextChoices):
    """Специальное звание (фиксированный список — решение 17.12.2026)."""

    PRIVATE = "private", "рядовой вн. сл."
    JUNIOR_SERGEANT = "junior_sergeant", "младший сержант вн. сл."
    SERGEANT = "sergeant", "сержант вн. сл."
    SENIOR_SERGEANT = "senior_sergeant", "старший сержант вн. сл."
    MAJOR_SERGEANT = "major_sergeant", "старшина вн. сл."
    WARRANT_OFFICER = "warrant_officer", "прапорщик вн. сл."
    SENIOR_WARRANT_OFFICER = "senior_warrant_officer", "старший прапорщик вн. сл."
    JUNIOR_LIEUTENANT = "junior_lieutenant", "младший лейтенант вн. сл."
    LIEUTENANT = "lieutenant", "лейтенант вн. сл."
    SENIOR_LIEUTENANT = "senior_lieutenant", "старший лейтенант вн. сл."
    CAPTAIN = "captain", "капитан вн. сл."
    MAJOR = "major", "майор вн. сл."
    LIEUTENANT_COLONEL = "lieutenant_colonel", "подполковник вн. сл."
    COLONEL = "colonel", "полковник вн. сл."
    MAJOR_GENERAL = "major_general", "генерал-майор вн. сл."
    LIEUTENANT_GENERAL = "lieutenant_general", "генерал-лейтенант вн. сл."
    COLONEL_GENERAL = "colonel_general", "генерал-полковник вн. сл."


class Course(models.IntegerChoices):
    """Курс обучения (всего 4)."""

    FIRST = 1, "1 курс"
    SECOND = 2, "2 курс"
    THIRD = 3, "3 курс"
    FOURTH = 4, "4 курс"


class Department(TimestampedModel):
    """Подразделение (факультет, кафедра, отдел) — справочник личного состава."""

    name = models.CharField("название", max_length=255, unique=True)
    short_name = models.CharField("краткое название", max_length=100, blank=True)
    order = models.PositiveIntegerField("порядок", default=0)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "подразделение"
        verbose_name_plural = "подразделения"

    def __str__(self) -> str:
        return self.short_name or self.name


class Group(TimestampedModel):
    """Учебная группа. Курс (1–4) — свойство группы (`cadet.group.course`)."""

    name = models.CharField("название", max_length=100)
    course = models.PositiveSmallIntegerField("курс", choices=Course.choices)

    class Meta:
        ordering = ("course", "name")
        constraints = (
            models.UniqueConstraint(
                fields=("course", "name"), name="personnel_group_course_name_unique"
            ),
        )
        verbose_name = "группа"
        verbose_name_plural = "группы"

    def __str__(self) -> str:
        return f"{self.get_course_display()}, {self.name}"


class PersonBase(TimestampedModel):
    """Общие поля всех категорий личного состава.

    Обязательны только ФИО и дата рождения; остальные поля необязательны,
    чтобы записи можно было заводить постепенно. Телефон — обычный текст
    (нормализация из `apps.accounts` здесь не используется — решение 17.12.2026).
    """

    full_name = models.CharField("ФИО", max_length=255)
    birth_date = models.DateField("дата рождения")
    birth_place = models.CharField("место рождения", max_length=255, blank=True)
    gender = models.CharField("пол", max_length=10, choices=Gender.choices, blank=True)
    position = models.CharField("должность", max_length=255, blank=True)
    phone = models.CharField("телефон", max_length=50, blank=True)
    passport_series = models.CharField("серия паспорта", max_length=20, blank=True)
    passport_number = models.CharField("номер паспорта", max_length=20, blank=True)
    passport_unit_code = models.CharField("код подразделения", max_length=20, blank=True)
    passport_issued_by = models.CharField("кем выдан", max_length=255, blank=True)
    passport_issue_date = models.DateField("дата выдачи", null=True, blank=True)
    snils = models.CharField("СНИЛС", max_length=30, blank=True)
    inn = models.CharField("ИНН", max_length=30, blank=True)
    registration_address = models.CharField("прописка", max_length=255, blank=True)
    residence_address = models.CharField("место проживания", max_length=255, blank=True)
    email = models.EmailField("эл. почта", blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name="учётная запись",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="%(class)s",
        help_text="Учётная запись пользователя, если она есть (у большинства людей её нет).",
    )

    class Meta:
        abstract = True
        ordering = ("full_name", "id")

    def __str__(self) -> str:
        return self.full_name


class UniformedPerson(models.Model):
    """Звание, личный номер и номер удостоверения — только у курсантов и сотрудников."""

    rank = models.CharField("звание", max_length=50, choices=Rank.choices, blank=True)
    personnel_number = models.CharField("личный номер", max_length=50, blank=True)
    id_card_number = models.CharField("номер удостоверения", max_length=50, blank=True)

    class Meta:
        abstract = True


class Cadet(UniformedPerson, PersonBase):
    """Курсант (обучающийся)."""

    group = models.ForeignKey(
        Group,
        verbose_name="группа",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="cadets",
    )
    enrollment_order_number = models.CharField(
        "номер приказа о зачислении", max_length=100, blank=True
    )
    enrollment_order_date = models.DateField("дата приказа о зачислении", null=True, blank=True)
    came_from = models.CharField("от кого поступил", max_length=255, blank=True)
    contract_with = models.CharField("с кем заключил контракт", max_length=255, blank=True)

    class Meta:
        ordering = ("full_name", "id")
        indexes = (
            GinIndex(
                fields=["full_name"], name="personnel_cadet_fio_trgm", opclasses=["gin_trgm_ops"]
            ),
        )
        verbose_name = "курсант"
        verbose_name_plural = "курсанты"


class Employee(UniformedPerson, PersonBase):
    """Сотрудник (аттестованный личный состав)."""

    appointment_order_number = models.CharField(
        "номер приказа о назначении на должность", max_length=100, blank=True
    )
    appointment_order_date = models.DateField(
        "дата приказа о назначении на должность", null=True, blank=True
    )

    class Meta:
        ordering = ("full_name", "id")
        indexes = (
            GinIndex(
                fields=["full_name"],
                name="personnel_employee_fio_trgm",
                opclasses=["gin_trgm_ops"],
            ),
        )
        verbose_name = "сотрудник"
        verbose_name_plural = "сотрудники"


class Worker(PersonBase):
    """Работник (гражданский персонал) — только общие поля."""

    class Meta:
        ordering = ("full_name", "id")
        indexes = (
            GinIndex(
                fields=["full_name"], name="personnel_worker_fio_trgm", opclasses=["gin_trgm_ops"]
            ),
        )
        verbose_name = "работник"
        verbose_name_plural = "работники"

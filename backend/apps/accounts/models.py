"""Модели учётных записей: пользователь, роли/права/страницы, API-токены."""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from apps.core.models import TimestampedModel

from .fields import PhoneField


def normalize_email(value: str) -> str:
    """E-mail в едином виде: без пробелов по краям и в нижнем регистре."""
    return (value or "").strip().lower()


class User(AbstractUser):
    """Пользователь системы. Права выдаются через роли (UserRole → Role).

    Вход в API — по e-mail или телефону (см. `apps/accounts/api.py`, `login`),
    `username` остаётся внутренним идентификатором (админка, `issue_api_token`).
    """

    # e-mail обязателен и уникален; хранится в нижнем регистре (см. save/clean).
    email = models.EmailField("e-mail", unique=True)
    patronymic = models.CharField("отчество", max_length=150, blank=True)
    phone = PhoneField(
        "телефон",
        null=True,
        blank=True,
        unique=True,
        help_text="Формат +7XXXXXXXXXX; по телефону тоже можно войти.",
    )

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self) -> str:
        return self.full_name or self.username

    def clean(self) -> None:
        super().clean()
        # normalize_email в clean — чтобы validate_unique в формах сравнивал уже
        # приведённый к нижнему регистру адрес (и ловил дубли по регистру).
        self.email = normalize_email(self.email)

    def save(self, *args, **kwargs) -> None:
        self.email = normalize_email(self.email)
        super().save(*args, **kwargs)

    @property
    def full_name(self) -> str:
        """ФИО одной строкой (для отчётов, watermark и т.п.)."""
        parts = (self.last_name, self.first_name, self.patronymic)
        return " ".join(part.strip() for part in parts if part and part.strip())

    def get_full_name(self) -> str:
        return self.full_name


class Permission(TimestampedModel):
    """Право (код вида `tests.export_extended`). Справочник синхронизируется из кода.

    См. `apps/accounts/permissions.py` — там единственный источник истины о том,
    какие коды бывают. В БД хранятся только сами записи и их назначения ролям.
    """

    code = models.CharField("код", max_length=150, unique=True)
    name = models.CharField("название", max_length=255)
    group = models.CharField("группа", max_length=100, blank=True)
    order = models.PositiveIntegerField("порядок", default=0)

    class Meta:
        ordering = ("group", "order", "code")
        verbose_name = "право"
        verbose_name_plural = "права"

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class Page(TimestampedModel):
    """Страница фронтенда, доступ к которой выдаётся ролям."""

    code = models.SlugField("код", max_length=100, unique=True)
    title = models.CharField("название", max_length=150)
    path = models.CharField("путь", max_length=255)
    icon = models.CharField("иконка", max_length=100, blank=True)
    group = models.CharField(
        "группа меню",
        max_length=100,
        blank=True,
        help_text=(
            "Название группы в меню (например, «Личный состав»); "
            "пусто — пункт верхнего уровня."
        ),
    )
    order = models.PositiveIntegerField("порядок", default=0)
    is_active = models.BooleanField("активна", default=True)

    class Meta:
        ordering = ("order", "code")
        verbose_name = "страница"
        verbose_name_plural = "страницы"

    def __str__(self) -> str:
        return f"{self.code} ({self.path})"


class Role(TimestampedModel):
    """Роль. Наследует права и страницы всех родительских ролей (цепочка parent)."""

    code = models.SlugField("код", max_length=100, unique=True)
    name = models.CharField("название", max_length=150)
    parent = models.ForeignKey(
        "self",
        verbose_name="родительская роль",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    description = models.TextField("описание", blank=True)
    permissions = models.ManyToManyField(
        Permission, verbose_name="права", blank=True, related_name="roles"
    )
    pages = models.ManyToManyField(Page, verbose_name="страницы", blank=True, related_name="roles")

    class Meta:
        ordering = ("name",)
        verbose_name = "роль"
        verbose_name_plural = "роли"

    def __str__(self) -> str:
        return self.name


class UserRole(TimestampedModel):
    """Назначение роли пользователю."""

    user = models.ForeignKey(
        "accounts.User",
        verbose_name="пользователь",
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(
        Role, verbose_name="роль", on_delete=models.PROTECT, related_name="user_roles"
    )

    class Meta:
        constraints = (
            models.UniqueConstraint(fields=("user", "role"), name="accounts_userrole_unique"),
        )
        verbose_name = "роль пользователя"
        verbose_name_plural = "роли пользователей"

    def __str__(self) -> str:
        return f"{self.user} — {self.role}"


class ApiToken(TimestampedModel):
    """Персональный API-токен для внешних потребителей (Excel-макросы, скрипты).

    В БД хранится только sha256-хеш токена и его префикс — «сырой» токен
    показывается пользователю один раз при создании (см. apps/accounts/tokens.py).
    `expires_at = None` — постоянный токен.
    """

    user = models.ForeignKey(
        "accounts.User",
        verbose_name="пользователь",
        on_delete=models.CASCADE,
        related_name="api_tokens",
    )
    name = models.CharField("название", max_length=150)
    prefix = models.CharField("префикс", max_length=16, editable=False)
    key_hash = models.CharField("хеш токена", max_length=64, unique=True, editable=False)
    expires_at = models.DateTimeField("действует до", null=True, blank=True)
    last_used_at = models.DateTimeField("последнее использование", null=True, blank=True)
    last_used_ip = models.GenericIPAddressField(
        "IP последнего использования", null=True, blank=True
    )
    revoked_at = models.DateTimeField("отозван", null=True, blank=True)
    permissions = models.ManyToManyField(
        Permission,
        verbose_name="ограничение прав",
        blank=True,
        related_name="api_tokens",
        help_text="Если пусто — токен действует со всеми правами пользователя.",
    )

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "API-токен"
        verbose_name_plural = "API-токены"

    def __str__(self) -> str:
        return f"{self.name} ({self.prefix}…)"

    @property
    def is_active(self) -> bool:
        """Токен можно использовать: не отозван, не истёк, пользователь активен."""
        if self.revoked_at is not None or not self.user.is_active:
            return False
        return self.expires_at is None or self.expires_at > timezone.now()

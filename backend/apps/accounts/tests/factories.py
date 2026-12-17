"""Фабрики тестовых данных приложения accounts (factory_boy)."""
import factory
from django.contrib.auth import get_user_model

from apps.accounts.models import Page, Permission, Role

User = get_user_model()

# Пароль всех тестовых пользователей, созданных через UserFactory.
DEFAULT_PASSWORD = "Test-pass-12345"


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"user{n}")
    first_name = "Иван"
    last_name = "Иванов"
    patronymic = "Иванович"
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        self.set_password(extracted or DEFAULT_PASSWORD)
        if create:
            self.save(update_fields=["password"])


class RoleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Role

    code = factory.Sequence(lambda n: f"role{n}")
    name = factory.Sequence(lambda n: f"Роль {n}")


class PermissionFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Permission

    code = factory.Sequence(lambda n: f"test.permission{n}")
    name = factory.Sequence(lambda n: f"Тестовое право {n}")
    group = "Тест"


class PageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Page

    code = factory.Sequence(lambda n: f"page{n}")
    title = factory.Sequence(lambda n: f"Страница {n}")
    path = factory.Sequence(lambda n: f"/page{n}")
    order = factory.Sequence(lambda n: n)

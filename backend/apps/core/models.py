"""Абстрактные миксины, общие для моделей всех приложений.

Своих таблиц у приложения core нет, поэтому миграций для него не будет.
"""
from django.db import models


class TimestampedModel(models.Model):
    """Добавляет даты создания и последнего изменения записи."""

    created_at = models.DateTimeField("создано", auto_now_add=True)
    updated_at = models.DateTimeField("изменено", auto_now=True)

    class Meta:
        abstract = True


class ArchivedModel(models.Model):
    """Мягкое архивирование вместо удаления (тесты, записи и т.п.)."""

    is_archived = models.BooleanField("в архиве", default=False, db_index=True)
    archived_at = models.DateTimeField("дата архивации", null=True, blank=True)

    class Meta:
        abstract = True

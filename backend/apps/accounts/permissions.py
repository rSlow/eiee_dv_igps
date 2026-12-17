"""Реестр прав — единственный источник истины о допустимых кодах.

Схема работы:
- в коде есть константы (`Perm`) и их описание (`PERMISSIONS`);
- команда `manage.py sync_rbac` переносит `PERMISSIONS` в таблицу `Permission`;
- в админке права назначаются ролям и пользователям (без деплоя).

Новое право = новая константа + деплой. Проверка в коде — только через `Perm.*`,
поэтому опечататься в строковом коде невозможно.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PermissionDef:
    """Описание права для синхронизации с БД и отображения в админке."""

    code: str
    name: str
    group: str = ""


class Perm:
    """Коды прав (константы для проверок в коде)."""

    # Системные
    SYSTEM_LOGS_VIEW = "system.logs.view"

    # Личный состав
    PERSONNEL_VIEW = "personnel.view"

    # Строевки
    STROEVKI_CREATE = "stroevki.create"
    STROEVKI_EXPORT = "stroevki.export"
    STROEVKI_EXPORT_ALL = "stroevki.export_all"

    # Журнал оценок
    JOURNAL_CORRECT = "journal.correct"

    # Тесты
    TESTS_MANAGE = "tests.manage"
    TESTS_EXPORT_SUMMARY = "tests.export_summary"
    TESTS_EXPORT_EXTENDED = "tests.export_extended"


PERMISSIONS: tuple[PermissionDef, ...] = (
    PermissionDef(Perm.SYSTEM_LOGS_VIEW, "Просмотр логов системы", "Система"),
    PermissionDef(Perm.PERSONNEL_VIEW, "Просмотр личного состава", "Личный состав"),
    PermissionDef(Perm.STROEVKI_CREATE, "Подача строевок", "Строевки"),
    PermissionDef(Perm.STROEVKI_EXPORT, "Экспорт строевок по своим подразделениям", "Строевки"),
    PermissionDef(
        Perm.STROEVKI_EXPORT_ALL,
        "Экспорт строевок по всем подразделениям",
        "Строевки",
    ),
    PermissionDef(Perm.JOURNAL_CORRECT, "Исправление оценок в журнале", "Журнал"),
    PermissionDef(Perm.TESTS_MANAGE, "Управление тестами", "Тесты"),
    PermissionDef(Perm.TESTS_EXPORT_SUMMARY, "Выгрузка кратких результатов тестов", "Тесты"),
    PermissionDef(Perm.TESTS_EXPORT_EXTENDED, "Выгрузка расширенных результатов тестов", "Тесты"),
)

PERMISSION_CODES: frozenset[str] = frozenset(definition.code for definition in PERMISSIONS)

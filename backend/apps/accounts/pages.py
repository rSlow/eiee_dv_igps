"""Реестр страниц фронтенда.

Код страницы — ключ, по которому фронт находит компонент (`pagesRegistry[code]`).
Команда `manage.py sync_rbac` создаёт записи в таблице `Page` для всех страниц
из реестра; доступ к странице выдаётся ролям в админке (Role.pages).
Администратор может добавить свою страницу в админке — синхронизация её не удалит.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PageDef:
    """Описание страницы для синхронизации с БД."""

    code: str
    title: str
    path: str
    icon: str = ""
    order: int = 0
    # Название группы меню (например, «Личный состав»); пусто — пункт верхнего уровня.
    group: str = ""


# Группа меню для раздела «Личный состав» (подпункты — отдельные страницы).
PERSONNEL_GROUP = "Личный состав"


class Pages:
    """Коды страниц (константы для кода/тестов)."""

    PROFILE = "profile"
    PERSONNEL_CADETS = "personnel-cadets"
    PERSONNEL_EMPLOYEES = "personnel-employees"
    PERSONNEL_WORKERS = "personnel-workers"
    STROEVKI = "stroevki"
    JOURNAL = "journal"
    TESTS = "tests"
    TESTING = "testing"


PAGES: tuple[PageDef, ...] = (
    PageDef(Pages.PROFILE, "Профиль", "/profile", "user", 10),
    PageDef(
        Pages.PERSONNEL_CADETS,
        "Курсанты",
        "/personnel/cadets",
        "users",
        21,
        PERSONNEL_GROUP,
    ),
    PageDef(
        Pages.PERSONNEL_EMPLOYEES,
        "Сотрудники",
        "/personnel/employees",
        "users",
        22,
        PERSONNEL_GROUP,
    ),
    PageDef(
        Pages.PERSONNEL_WORKERS,
        "Работники",
        "/personnel/workers",
        "users",
        23,
        PERSONNEL_GROUP,
    ),
    PageDef(Pages.STROEVKI, "Строевки", "/stroevki", "clipboard", 30),
    PageDef(Pages.JOURNAL, "Журнал", "/journal", "book", 40),
    PageDef(Pages.TESTS, "Тесты", "/tests", "list", 50),
    PageDef(Pages.TESTING, "Прохождение тестов", "/testing", "check", 60),
)

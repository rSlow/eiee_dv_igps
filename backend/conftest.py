"""Общие фикстуры pytest для всего бэкенда."""
import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _clear_cache():
    """Throttle-лимиты и кеш RBAC хранятся в cache — изолируем тесты друг от друга."""
    cache.clear()
    yield
    cache.clear()

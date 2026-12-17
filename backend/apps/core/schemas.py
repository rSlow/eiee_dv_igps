"""Схемы, общие для API всех приложений."""
from typing import Any

from ninja import Schema


class ErrorDetail(Schema):
    """Одна ошибка в конкретном поле запроса (query/body/path)."""

    loc: list[str]
    message: str
    type: str | None = None


class ErrorResponse(Schema):
    """Единый формат ошибки API (см. apps.core.errors).

    Любой ответ с кодом >= 400 выглядит так::

        {"code": "validation_error", "message": "...", "details": [...]}
    """

    code: str
    message: str
    details: Any = None


class PageMeta(Schema):
    """Метаданные страницы списка (см. apps.core.pagination.paginate)."""

    page: int
    page_size: int
    total: int
    pages: int

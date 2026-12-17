"""Хелперы для списковых эндпоинтов: безопасная сортировка по «белому списку»."""
from collections.abc import Iterable

from django.db.models import QuerySet


def apply_ordering(
    queryset: QuerySet,
    ordering: str | None,
    *,
    allowed: Iterable[str],
    default: str | None = None,
) -> QuerySet:
    """Сортировка по параметру `ordering` (`field` или `-field`), только из `allowed`.

    Пример::

        apply_ordering(qs, ordering, allowed=("full_name", "created_at"), default="-created_at")

    Несколько полей можно передать через запятую (`ordering=-created_at,full_name`).
    Неизвестные поля молча отбрасываются — это защищает и от `FieldError`, и от
    сортировки по тяжёлым/непредусмотренным полям. Если не осталось ни одного
    допустимого поля, применяется `default` (тоже может быть списком через запятую).
    """
    allowed_set = set(allowed)

    def _parse(value: str | None) -> list[str]:
        result: list[str] = []
        for raw in (value or "").split(","):
            field = raw.strip()
            if not field:
                continue
            if field.lstrip("-") in allowed_set:
                result.append(field)
        return result

    fields = _parse(ordering) or _parse(default)
    if fields:
        return queryset.order_by(*fields)
    return queryset

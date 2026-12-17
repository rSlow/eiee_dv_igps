"""Пагинация списков: единый контракт `page`/`page_size` для всех модулей.

Пример использования в эндпоинте::

    class EmployeePage(Schema):
        items: list[EmployeeOut]
        meta: PageMeta

    @router.get("/", response=EmployeePage)
    def list_employees(request, page: int = 1, page_size: int = DEFAULT_PAGE_SIZE):
        queryset = apply_ordering(Employee.objects.all(), ordering, allowed=EMPLOYEE_SORT_FIELDS)
        items, meta = paginate(queryset, page=page, page_size=page_size)
        return {"items": [EmployeeOut.from_orm(item) for item in items], "meta": meta}
"""
from typing import TypeVar

from django.core.paginator import EmptyPage, Paginator
from django.db.models import QuerySet

from .schemas import PageMeta

T = TypeVar("T")

# Значения по умолчанию для всех списковых эндпоинтов.
DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 500


def paginate(
    queryset: "QuerySet[T]",
    *,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> tuple[list[T], PageMeta]:
    """Отдаёт одну страницу списка и метаданные к ней.

    `page` меньше 1 трактуется как 1, `page_size` ограничивается
    диапазоном 1..MAX_PAGE_SIZE. Страница за пределами списка — это не
    ошибка: возвращается пустой `items` (фронту проще листать таблицу).
    """
    page = max(page, 1)
    page_size = min(max(page_size, 1), MAX_PAGE_SIZE)

    paginator = Paginator(queryset, page_size)
    try:
        page_obj = paginator.page(page)
    except EmptyPage:
        return [], PageMeta(
            page=page,
            page_size=page_size,
            total=paginator.count,
            pages=paginator.num_pages,
        )

    return (
        list(page_obj.object_list),
        PageMeta(
            page=page,
            page_size=page_size,
            total=paginator.count,
            pages=paginator.num_pages,
        ),
    )

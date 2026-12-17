"""Экспорт табличных данных в XLSX (openpyxl) — общий для всех модулей."""
from collections.abc import Iterable, Sequence
from io import BytesIO
from typing import Any
from urllib.parse import quote

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def build_xlsx(
    *,
    headers: Sequence[str],
    rows: Iterable[Sequence[Any]],
    title: str = "Лист1",
    widths: dict[int, int] | None = None,
) -> bytes:
    """Собирает xlsx-книгу в память.

    `widths` — ширина колонок по номеру с 1 (dict[int, int]); по умолчанию 18.
    Шапка выделяется жирным, включается автофильтр и закрепление шапки.
    """
    workbook = Workbook()
    sheet = workbook.active
    # Excel ограничивает имя листа 31 символом
    sheet.title = title[:31]

    sheet.append(list(headers))
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for row in rows:
        sheet.append(list(row))

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for index in range(1, len(headers) + 1):
        sheet.column_dimensions[get_column_letter(index)].width = (widths or {}).get(index, 18)

    stream = BytesIO()
    workbook.save(stream)
    return stream.getvalue()


def xlsx_response(
    *,
    filename: str,
    headers: Sequence[str],
    rows: Iterable[Sequence[Any]],
    title: str = "Лист1",
    widths: dict[int, int] | None = None,
) -> HttpResponse:
    """Готовый HTTP-ответ с выгрузкой xlsx (скачивание файла).

    Имя файла передаётся в RFC 5987 (`filename*`), чтобы кириллица корректно
    отображалась в браузерах.
    """
    content = build_xlsx(headers=headers, rows=rows, title=title, widths=widths)
    response = HttpResponse(content, content_type=XLSX_CONTENT_TYPE)
    response["Content-Disposition"] = f"attachment; filename*=UTF-8''{quote(filename)}"
    return response

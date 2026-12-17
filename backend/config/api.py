"""Корневой экземпляр NinjaAPI.

OpenAPI-схема доступна по адресу /api/openapi.json, Swagger UI — /api/docs.
Схема экспортируется в файл `docs/api/openapi.json` (make openapi), из него
фронтенд генерирует типы (npm run gen:api).

Роутеры приложений подключаются здесь: api.add_router("<префикс>/", router).
"""
from ninja import NinjaAPI

from apps.core.errors import register_exception_handlers

api = NinjaAPI(
    title="ДВ ИГПС API",
    version="1.0.0",
    description=(
        "API системы ДВ ИГПС: личный состав, строевые записки, журнал оценок, "
        "тестирование. Авторизация — JWT для веб-интерфейса и персональные "
        "API-токены для внешних потребителей (Excel-макросы, скрипты)."
    ),
    urls_namespace="api",
)

# Единый формат ошибок: {"code", "message", "details"} — см. apps/core/errors.py.
register_exception_handlers(api)


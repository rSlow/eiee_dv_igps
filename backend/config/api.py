"""Корневой экземпляр NinjaAPI.

OpenAPI-схема доступна по адресу /api/openapi.json, Swagger UI — /api/docs.
Схема экспортируется в файл `docs/api/openapi.json` (make openapi), из него
фронтенд генерирует типы (npm run gen:api).

Роутеры приложений подключаются здесь: api.add_router("<префикс>/", router).
"""
from ninja import NinjaAPI

from apps.accounts.api import router as accounts_router
from apps.accounts.auth import AppAuth
from apps.core.errors import register_exception_handlers
from apps.personnel.api import router as personnel_router

api = NinjaAPI(
    title="eios.dv.ipgs.ru API",
    version="1.0.0",
    description=(
        "API ЭИОС: личный состав, строевые записки, журнал оценок, "
        "тестирование. Авторизация — JWT для веб-интерфейса и персональные "
        "API-токены для внешних потребителей (Excel-макросы, скрипты)."
    ),
    urls_namespace="api",
    # Все эндпоинты закрыты по умолчанию; публичные помечаются auth=None.
    auth=AppAuth(),
)

# Единый формат ошибок: {"code", "message", "details"} — см. apps/core/errors.py.
register_exception_handlers(api)

api.add_router("auth/", accounts_router)
api.add_router("personnel/", personnel_router)


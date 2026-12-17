"""Корневой экземпляр NinjaAPI.

OpenAPI-схема доступна по адресу /api/openapi.json, Swagger UI — /api/docs.
Именно из /api/openapi.json фронтенд генерирует типы (npm run gen:api).

Роутеры приложений подключаются здесь: api.add_router("<префикс>/", router).
"""
from ninja import NinjaAPI

api = NinjaAPI(
    title="ДВ ИГПС API",
    version="1.0.0",
    urls_namespace="api",
)

"""Корневой экземпляр NinjaAPI.

OpenAPI-схема доступна по адресу /api/openapi.json, Swagger UI — /api/docs.
Именно из /api/openapi.json фронтенд генерирует типы (npm run gen:api).
"""
from ninja import NinjaAPI

from apps.content.api import router as content_router

api = NinjaAPI(
    title="ДВ ИГПС API",
    version="1.0.0",
    urls_namespace="api",
)

api.add_router("content/", content_router)

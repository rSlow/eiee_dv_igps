"""Роутер API приложения «Контент».

Эндпоинты добавляются декораторами `@router.get(...)` / `@router.post(...)`.
Роутер подключается в `config/api.py`: `api.add_router("content/", router)`.
"""
from ninja import Router

router = Router(tags=["content"])


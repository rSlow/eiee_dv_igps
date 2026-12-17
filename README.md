# ДВ ИГПС

## API (django-ninja)

Вместо DRF используется [django-ninja](https://django-ninja.dev/).

- `/api/openapi.json` — OpenAPI-схема (источник истины для типов фронтенда)
- `/api/docs` — Swagger UI

Корневой экземпляр `NinjaAPI` — `backend/config/api.py`,
роутеры приложений подключаются там же через `api.add_router(...)`.
Внутри приложения схемы лежат в `schemas.py`, эндпоинты — в `api.py`.

### Авторизация и права

- Вход: `POST /api/auth/login` (`{"login","password"}`, где `login` — e-mail или
  телефон в любом написании: `+7 (999) 123-45-67`, `8 999 123 45 67`, `9991234567`;
  вход по логину не используется) → `{access, refresh}`;
  обновление — `POST /api/auth/refresh` (ротация, старый refresh в blacklist),
  выход — `POST /api/auth/logout`. Токен передаётся в заголовке
  `Authorization: Bearer <access>`.
- Профиль и доступы: `GET /api/auth/me` (роли, права, доступные страницы).
- Персональные API-токены для Excel/скриптов: `GET|POST /api/auth/api-tokens`,
  `DELETE /api/auth/api-tokens/{id}`. Значение токена показывается один раз;
  он подставляется в тот же заголовок `Authorization: Bearer <token>`.
  Выпустить токен из консоли (себе или другому пользователю):
  `python manage.py issue_api_token <логин> --name "Excel"` (+ опции `--days N`,
  `--permission <код>`); значение токена печатается один раз.
- Права и страницы: реестры в коде (`backend/apps/accounts/permissions.py`,
  `pages.py`), перенос в БД — `python manage.py sync_rbac`; раздача ролям —
  в админке Django (`/admin/`). Подробности — `docs/architecture.md`, §3.

### Тесты бэкенда

```bash
cd backend
.venv\Scripts\python.exe -m pytest --reuse-db    # или --create-db после смены миграций
```

### Типы на фронтенде

Схема экспортируется в `docs/api/openapi.json` (файл коммитится), типы
генерируются из него в `frontend/src/shared/types/api.d.ts`:

```bash
# 1) обновить схему из бэкенда (из корня проекта, запущенный сервер не нужен)
make openapi
# или вручную:
cd backend && uv run python manage.py export_openapi_schema --api config.api.api --output ../docs/api/openapi.json --indent 2

# 2) перегенерировать типы
cd frontend
npm run gen:api
```

Файл `api.d.ts` коммитится в git (исключение в `frontend/.gitignore`), иначе
`npm run build` в Docker/CI не соберётся — типам неоткуда взяться. Файл схемы
`docs/api/openapi.json` тоже коммитится — чтобы `gen:api` не требовал
запущенного бэкенда.

Готовый типизированный клиент — `frontend/src/shared/api/client.ts`
(`apiClient` на `openapi-fetch`, `$api` на `openapi-react-query`).
В dev-режиме `/api` проксируется Vite на `http://127.0.0.1:8000`
(см. `frontend/vite.config.ts`), адрес можно переопределить через `VITE_API_URL`.

## Локальная разработка

Окружение: скопировать `.env.example` в `.env` и при необходимости поправить
(`copy .env.example .env`). Права доступа/переменные окружения описаны в
`docs/architecture.md` (§4).

Бэкенд (Django dev-сервер с autoreload, `DEBUG=True` из `.env`):

```bash
uv run --directory backend python manage.py runserver 127.0.0.1:8000
```

Фронтенд — Vite (`npm run dev`) с hot reload:

```bash
cd frontend
npm run dev        # http://localhost:5173
```

Vite проксирует `/api/`, `/admin/`, `/ckeditor5/`, `/static/`, `/media/` в Django
(см. `frontend/vite.config.ts`), поэтому CORS не нужен. Открывать можно:

- напрямую http://localhost:5173 — хостовый nginx не участвует;
- через хостовый nginx (`deploy/nginx/dev.conf`) на http://localhost — он проксирует
  те же префиксы в Django, остальное в Vite (websocket-заголовки для HMR прописаны).

Контейнер `frontend` в dev не нужен — он для прод-подачи статики. Поднимать его
имеет смысл только для проверки прод-сборки:
`docker compose --profile prod up -d --build frontend`.

## Деплой (nginx на хосте + docker compose)

SPA и API отдаются с одного origin, поэтому CORS не нужен, `VITE_API_URL` не задаётся.
Конфиги nginx лежат в репозитории:

- `deploy/nginx/dev.conf` — локальная разработка: `/api/`, `/admin/`, `/ckeditor5/`,
  `/static/`, `/media/` идут в Django (`127.0.0.1:8000`, `DEBUG=True` — он раздаёт
  static/media сам), остальное — в контейнер `frontend` (`127.0.0.1:3000`);
- `deploy/nginx/prod.conf` — прод: HTTPS + редирект с 80, `/static/` и `/media/`
  отдаёт nginx с диска (`./data/staticfiles` — `collectstatic` из `backend-init`,
  и `./data/media` — загрузки CKEditor), т.к. при `DEBUG=False` Django их не раздаёт;
  `/api/`, `/admin/`, `/ckeditor5/` — в Django, остальное — в контейнер `frontend`.

Подключение конфига:

```bash
sudo ln -s /полный/путь/к/проекту/deploy/nginx/dev.conf /etc/nginx/sites-enabled/dv_igps.conf
sudo nginx -t && sudo systemctl reload nginx
```

Для `prod.conf` нужно заменить в файле домен, пути к сертификатам
(`/etc/letsencrypt/live/igps.example.ru/`) и путь к проекту (`/opt/eiee_dv_igps`).
В `.env` на проде обязательно задать `ALLOWED_HOSTS=<домен или IP>` (например
`ALLOWED_HOSTS=igps.example.ru`) и `CSRF_TRUSTED_ORIGINS=https://igps.example.ru` —
иначе Django ответит `400 DisallowedHost`, т.к. `prod.py` по умолчанию пускает
только `127.0.0.1,localhost`.


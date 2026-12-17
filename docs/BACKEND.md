# Бэкенд — краткий справочник

Выжимка для быстрого старта в новом чате: где что лежит, какие конвенции и грабли.
Полные решения — `docs/architecture.md`, актуальный статус — `docs/HANDOFF.md`.

## Стек и команды

Django 6.1 + django-ninja 1.8 + django-ninja-jwt + PostgreSQL 16, зависимости через `uv`.
Запуск команд — из `backend/` (там лежит `manage.py`, пакет `config`, приложения `apps`).

```
.venv\Scripts\python.exe -X utf8 manage.py <команда>          # всегда с -X utf8 (кириллица)
.venv\Scripts\python.exe -X utf8 -m pytest --reuse-db         # тесты (--create-db после миграций)
.venv\Scripts\ruff.exe check .   /   .venv\Scripts\ruff.exe format .
```

- Настройки: `config/settings/base.py`, `dev.py`, `prod.py`, `test.py`; `.env` в корне
  репозитория (`BASE_DIR.parent / ".env"`), образец — `.env.example`.
- `DJANGO_SETTINGS_MODULE` для pytest — `config.settings.test` (в `pyproject.toml`).
- Тестовая БД — Postgres `test_dv_igps_db`, хешер паролей MD5 (`test.py`); `backend/conftest.py`
  чистит cache между тестами.
- ruff: line-length 100, target py312, first-party `apps`/`config`, игнор RUF001–003
  (кириллица в текстах), `migrations` исключены; в `config/settings/*` разрешён `import *`.

## Карта кода

```
backend/
  config/api.py        NinjaAPI (title, auth=AppAuth(), обработчики ошибок, add_router)
  config/urls.py       /api/ → api.urls, /admin/, медиа/статика
  config/settings/     base / dev / prod / test
  apps/core/           общее: models, errors, pagination, queryset, schemas, xlsx
  apps/accounts/       User, RBAC, JWT + API-токены, /api/auth/*
  apps/personnel/      личный состав: Cadet, Employee, Worker, Department, Group
```

- `apps.core` своих таблиц не имеет (только абстрактные миксины) → миграций нет.
- Приложения с моделями и миграциями: `apps.accounts` (`0001_initial`,
  `0002_user_phone_alter_user_email`) и `apps.personnel` (`0001_initial` — таблицы
  + `TrigramExtension` pg_trgm; в `INSTALLED_APPS` есть `django.contrib.postgres`).
- Роутеры подключаются в `config/api.py`: `api.add_router("auth/", accounts_router)` —
  новое приложение = новый `add_router("<префикс>/", router)`.

## Контракты API (обязательны для всех модулей)

1. **Доступ закрыт по умолчанию** — `NinjaAPI(auth=AppAuth())`. Публичный эндпоинт
   помечается `auth=None` (так сделаны `login` и `refresh`).
2. **Единый формат ошибок** `{"code", "message", "details"}` для всех статусов >= 400
   (включая 422 ninja и 429). Бизнес-ошибки — только `raise APIError(code, message,
   status_code=..., details=...)` из `apps.core.errors`; не бросать `HttpError` руками.
3. **Списки**: `page` (с 1) и `page_size` (дефолт 50, максимум 500) →
   `items, meta = paginate(qs, page=..., page_size=...)`, схема ответа
   `{items: list[X], meta: PageMeta}` (`PageMeta` — `page/page_size/total/pages`).
   Страница за пределами — пустой `items`, не ошибка.
4. **Сортировка**: `ordering` — `field` / `-field` / несколько через запятую;
   `apply_ordering(qs, ordering, allowed=("full_name", "created_at"), default="-created_at")`.
   Поля только из белого списка, прочие молча отбрасываются.
5. **Права**: `require_permission(request, Perm.X)` → 403 `permission_denied`
   (учитывает сужение прав API-токеном). Новое право = константа в `Perm` + запись в
   `PERMISSIONS` + `manage.py sync_rbac` (устаревшие права удаляются из БД).
6. **Страницы фронта**: `PageDef` в `apps/accounts/pages.py` (`Pages.*` — константы кодов;
   `PageDef.group` — необязательная группа меню, например «Личный состав»);
   `sync_rbac` создаёт/обновляет записи `Page`, лишние из БД не удаляет (устаревшую
   страницу убирать в админке/шеллом). Доступ ролям выдаётся в админке (`Role.pages`).
7. **XLSX**: `build_xlsx(headers=..., rows=..., title=..., widths={1: 20}) -> bytes`,
   `xlsx_response(filename=..., ...) -> HttpResponse` (RFC 5987 для кириллицы).
8. **Модели**: наследовать `TimestampedModel` (`created_at`/`updated_at`) и при мягком
   удалении `ArchivedModel` (`is_archived`/`archived_at`).

## Авторизация и RBAC (`apps/accounts`)

- `User(AbstractUser)` + `patronymic`, свойство `full_name`; `AUTH_USER_MODEL = "accounts.User"`.
  `email` — обязателен и уникален, хранится в нижнем регистре (`normalize_email` в `clean()/save()`
  модели); `phone` — `PhoneField` (`apps/accounts/fields.py`), необязателен, нормализуется
  к `+7XXXXXXXXXX` (`apps/accounts/phone.py`, `normalize_phone`) и уникален (NULL — пустой).
  `username` — внутренний идентификатор (админка, `issue_api_token`), **для входа не используется**.
- `AppAuth(HttpBearer)`: `token.count(".") == 2` → JWT (`ninja_jwt`), иначе — API-токен
  (`ApiToken`, sha256-хеш в `key_hash`, префикс для показа, `expires_at=None` — постоянный,
  `revoked_at`, M2M `permissions` сужает права пользователя). `request.user` +
  `request.api_token`. `last_used_at`/IP пишутся не чаще раза в 5 минут (cache.add).
- Вход: `POST /api/auth/login` (`{login, password}`), `login` — e-mail или телефон
  (резолвер `find_user_by_login` в `services.py`); ответ 401 `invalid_credentials` единый
  для «не найден» и «неверный пароль» (время ответа выравнивается хешированием пароля).
- JWT: access 30 мин / refresh 14 дней (`JWT_ACCESS_MINUTES`/`JWT_REFRESH_DAYS`);
  `/api/auth/refresh` ротирует пару и blacklist'ит старый refresh; `/api/auth/logout`
  blacklist'ит переданный refresh. Логин троттлится `LoginRateThrottle` (scope `login`).
- Роли: `Role.parent` — наследование прав/страниц по цепочке предков; `UserRole` —
  назначение (unique user+role); суперпользователь получает все права реестра и все
  активные страницы.
- Кеш доступов — по «эпохе RBAC» (`accounts:rbac:epoch` в cache, TTL 300 с); сигналы
  (`signals.py`) меняют эпоху при изменении ролей/прав/страниц/пользователей.
  Поэтому после правок RBAC в БД напрямую — `bump_rbac_epoch()` или перезапуск.
- `/api/auth/me` → `{id, username, full_name, email, phone, is_superuser, roles, permissions, pages}`;
  `pages` (`code/title/path/icon/order/group`) — источник меню и маршрутов фронта;
  страницы с одинаковым `group` фронт показывает раскрывающейся группой меню.
- Команды: `manage.py sync_rbac`; `manage.py issue_api_token <логин> [--name] [--days]
  [--permission <код>]` (сырой токен печатается один раз).

## Личный состав (`apps.personnel`, реализовано)

- Три отдельные таблицы — `Cadet`, `Employee`, `Worker`; общие поля — абстрактный
  `PersonBase` (`full_name` и `birth_date` обязательны, остальное необязательно;
  телефон — обычный `CharField`, `PhoneField` из accounts не используется; `user` —
  необязательный `OneToOne` к `accounts.User`, `related_name="%(class)s"`).
  Звание (`rank`, choices `Rank`), `personnel_number`, `id_card_number` — миксин
  `UniformedPerson` (только курсанты и сотрудники).
- Справочники: `Department` (название, краткое, порядок; пока без FK у людей),
  `Group` (`name`, `course` 1–4, unique `course+name`). Курс курсанта = `group.course`.
- Поиск по ФИО — `full_name__icontains` + GIN-индекс `gin_trgm_ops` (pg_trgm;
  `TrigramExtension` в миграции — доверенное расширение PG 13+, владелец БД может
  создать его без суперпользователя).
- Право `personnel.view` (`Perm.PERSONNEL_VIEW`). API `/api/personnel/*` — только
  чтение: `GET /cadets`, `/employees`, `/workers` (`search`, `rank`, `gender`,
  `group`, `course`, `ordering`, `page`, `page_size`), `GET /<категория>/{id}`,
  `/options`, `/groups`, `/departments`. Белые списки сортировки — `CADET_SORT_FIELDS`
  и т.д.; id колонок таблицы фронта совпадают с именами полей (в т.ч. `group__course`,
  `group__name`).
- Данные заводятся в админке: fieldsets (личные данные / служебные / документы /
  контакты / учётная запись), поиск, фильтры (`rank`, `gender`, `group__course`),
  `autocomplete_fields` для групп.
- Страницы фронта раздела (в `apps/accounts/pages.py`, группа меню «Личный состав»):
  `personnel-cadets` (`/personnel/cadets`), `personnel-employees`, `personnel-workers`;
  в `pagesRegistry` фронта — по записи на каждую, право у всех `personnel.view`.

## Прочее

- **Кеш** (`CACHES`): LocMem, а при заданном `REDIS_URL` — Redis (на проде обязателен:
  у gunicorn несколько воркеров).
- **Throttle** (`NINJA_DEFAULT_THROTTLE_RATES`, env `THROTTLE_*`): `anon`, `auth`, `user`,
  `login` (10/min), `api_token`; за nginx — `NINJA_NUM_PROXIES=1` (реальный IP в XFF).
- **Логи**: консоль + `LOG_DIR/app.log` (суточная ротация, 14 файлов, UTF-8); логгеры
  `apps`, `django`, `ninja` (WARNING).
- **Время**: `USE_TZ=True`, `TIME_ZONE` из env (по умолчанию UTC).
- **OpenAPI**: `make openapi` (в корне) → `docs/api/openapi.json` →
  `cd frontend && npm run gen:api`. Схема коммитится.
- **CKEditor 5** подключён (`django_ckeditor_5`), загрузки — только staff.
- `MEDIA_ROOT`/`STATIC_ROOT` — рядом с `manage.py`, в docker проброшены на хост.

## Как добавить модуль (например `apps/personnel`)

1. Создать `backend/apps/personnel/` (`apps.py` с `name = "apps.personnel"`), добавить в
   `INSTALLED_APPS`.
2. Модели — от `TimestampedModel`/`ArchivedModel`, verbose_name/help_text по-русски.
3. `api.py`: `router = Router(tags=["..."])`; схемы — `Schema` (можно рядом в `api.py`,
   как в accounts, или в `schemas.py`); списки — `paginate` + `apply_ordering`.
4. `config/api.py`: `api.add_router("personnel/", personnel_router)`.
5. `makemigrations` → `migrate`; тесты в `apps/<app>/tests/` (pytest + `factory-boy`;
   фикстуры — `backend/conftest.py`, пример `user`/`login` — `accounts/tests/conftest.py`).
6. Новые права/страницы → `permissions.py`/`pages.py` → `sync_rbac` → `make openapi`.

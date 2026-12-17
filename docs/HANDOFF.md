# HANDOFF — состояние работ

Обновлено: 17.12.2026

## Статус

Готовы `apps.core` (фундамент) и `apps.accounts` (авторизация, RBAC, API-токены) + тесты.

Сделано:

- `apps.core`: `TimestampedModel`/`ArchivedModel`, единый формат ошибок
  (`APIError` + обработчики ninja), пагинация, сортировка, экспорт XLSX.
- `apps.accounts`:
  - `User` (AbstractUser + отчество, `full_name`), `Role` (иерархия `parent`,
    M2M permissions/pages), `Permission`, `Page`, `UserRole`, `ApiToken`;
  - `AppAuth` — единый `Authorization: Bearer <JWT|API-токен>`; JWT
    (`django-ninja-jwt`), refresh-ротация + blacklist;
  - `POST /api/auth/login|refresh|logout`, `GET /api/auth/me`,
    `GET|POST /api/auth/api-tokens`, `DELETE /api/auth/api-tokens/{id}`;
  - реестры прав/страниц в коде (`permissions.py`, `pages.py`), команда
    `manage.py sync_rbac`, кеш доступов с эпохой и сигналами;
  - throttle `login` (10/min), админка (роли, страницы, токены, UserAdmin);
  - миграция `accounts.0001_initial`; БД пересоздана (свой AUTH_USER_MODEL).
- Настройки: `AUTH_USER_MODEL`, `ninja_jwt` + token_blacklist, `NINJA_JWT`
  (30 мин / 14 дней), `config/settings/test.py` (MD5-хешер для тестов).
- Тесты (вариант B для accounts): 38 шт., `pytest` + `pytest-django` +
  `factory-boy` — `cd backend && python -m pytest --reuse-db`.
- OpenAPI: `docs/api/openapi.json` + `frontend/src/shared/types/api.d.ts`
  перегенерированы (в схеме появились `/api/auth/*`).
- Документация: `docs/architecture.md` (раздел 3 — под фактическую реализацию,
  добавлен раздел про тесты), `.env.example` (+ JWT).

Проверки: `ruff check .` — чисто; `python -m pytest --reuse-db` — 38 passed;
`makemigrations --check` — no changes; `manage.py check` — ок; `npm run gen:api` +
`npm run build` — ок.

## Следующий шаг

Каркас фронта на Mantine 9: провайдеры (QueryClient, Mantine, Router), `AppShell`
с меню из `/api/auth/me`, страница логина, реестр страниц (`pagesRegistry`),
guard по правам, `shared/ui/DataTable` (TanStack Table). Затем `apps.personnel`.

## Открытые вопросы

- Нужен ли суперпользователь: создать `manage.py createsuperuser` (после сброса БД
  пользователей нет).
- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить при реализации.

## Журнал сессий

- 17.12.2026 — разбор backlog, архитектура, `apps.core`, логирование, throttle,
  `.env.example`, ruff, экспорт OpenAPI в файл; `docs/architecture.md`.
- 17.12.2026 — `apps.accounts` (User/RBAC/JWT/API-токены), сброс dev-БД под свой
  AUTH_USER_MODEL, тесты (pytest, 38 шт.), обновление OpenAPI и типов фронта.
- 17.12.2026 — из админки убраны технические таблицы `ninja_jwt.token_blacklist`
  (Outstanding/Blacklisted tokens): blacklist пополняется автоматически при
  logout/ротации refresh, руками с ними ничего не делают.
- 17.12.2026 — отчество перенесено в блок «Персональная информация» (Фамилия,
  Имя, Отчество, e-mail); команда `manage.py issue_api_token` для выпуска
  персонального API-токена из консоли (+4 теста, всего 42).


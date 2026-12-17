# История работ (архив)

Сюда переносится всё завершённое из `docs/HANDOFF.md`, чтобы тот не разрастался.
Актуальное состояние — в `docs/HANDOFF.md`. Файл в `.clineignore` (агентом не читается).

## 17.12.2026 — разбор backlog и архитектура

- Разобраны требования `docs/backlog.md`, согласованы решения (стек, модули, права,
  API-токены, выгрузка SQL, тесты, фронтенд), зафиксированы в `docs/architecture.md`.

## 17.12.2026 — фундамент бэкенда (`bb254e4`)

- `apps.core`: `TimestampedModel`/`ArchivedModel`, единый формат ошибок (`APIError`
  + `register_exception_handlers`), пагинация (`paginate`/`PageMeta`), сортировка
  по белому списку (`apply_ordering`), экспорт XLSX (`build_xlsx`/`xlsx_response`).
- `config/api.py`: описание API + обработчики ошибок.
- `config/settings/base.py`: `apps.core`, `TIME_ZONE` из env, `CACHES` (LocMem /
  Redis при `REDIS_URL`), `NINJA_DEFAULT_THROTTLE_RATES` (вкл. `login` 10/min),
  `NINJA_NUM_PROXIES`, `LOGGING` (консоль + файл с суточной ротацией в `LOG_DIR`).
- docker-compose: `./data/logs:/app/logs`.
- OpenAPI: `docs/api/openapi.json` + `make openapi`; `npm run gen:api` читает файл.
- `.env.example`, `ruff` (dev-группа) + конфиг; `docs/architecture.md`.

## 17.12.2026 — брендирование (`d2bcea2`)

- `eios.dv.ipgs.ru` / «ЭИОС» в заголовке API и архитектуре, правка `.clineignore`.

## 17.12.2026 — `apps.accounts`: авторизация, RBAC, API-токены (`5ac61af`)

- Модели: `User` (AbstractUser + отчество, `full_name`), `Role` (иерархия `parent`,
  M2M permissions/pages), `Permission`, `Page`, `UserRole`, `ApiToken`.
- `AppAuth` — единый `Authorization: Bearer <JWT|API-токен>`; `django-ninja-jwt`
  + token_blacklist, ротация refresh (до 30 мин / 14 дней, env).
- Ручки: `POST /api/auth/login|refresh|logout`, `GET /api/auth/me`,
  `GET|POST /api/auth/api-tokens`, `DELETE /api/auth/api-tokens/{id}`.
- Реестры прав/страниц в коде (`permissions.py`, `pages.py`), команда `sync_rbac`,
  кеш доступов с эпохой и сигналами, `require_permission` → 403.
- Throttle логина, админка (роли, страницы, права read-only, токены, UserAdmin).
- Сброс dev-БД под свой `AUTH_USER_MODEL`, миграция `accounts.0001_initial`.
- Тесты (вариант B): pytest + pytest-django + factory-boy, 38 шт.;
  `config/settings/test.py` (MD5-хешер).
- OpenAPI и типы фронта перегенерированы.

## 17.12.2026 — админка и команда токенов (`ecc7309`, `0cfbf65`)

- Из админки убраны технические таблицы `ninja_jwt.token_blacklist`
  (Outstanding/Blacklisted tokens) — blacklist ведётся автоматически.
- Отчество перенесено в блок «Персональная информация» (Фамилия, Имя, Отчество, e-mail).
- Команда `manage.py issue_api_token <логин> [--name] [--days] [--permission]`
  + 4 теста (всего 42).

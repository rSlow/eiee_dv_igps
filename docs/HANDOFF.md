# HANDOFF — состояние работ

Обновлено: 17.12.2026

## Статус

Заложен фундамент бэкенда (`apps.core`) и инфраструктура разработки.

Сделано:

- `apps.core`: `TimestampedModel`/`ArchivedModel`, единый формат ошибок
  (`APIError` + `register_exception_handlers` для `NinjaAPI`), пагинация
  (`paginate`/`PageMeta`), сортировка по белому списку (`apply_ordering`),
  экспорт XLSX (`build_xlsx`/`xlsx_response`, openpyxl).
- `config/api.py`: описание API + подключение обработчиков ошибок.
- `config/settings/base.py`: `apps.core`, `TIME_ZONE` из env, `CACHES`
  (LocMem / Redis при `REDIS_URL`), `NINJA_DEFAULT_THROTTLE_RATES`
  (включая `login` 10/min), `NINJA_NUM_PROXIES`, `LOGGING` (консоль + файл
  с суточной ротацией в `LOG_DIR`).
- Docker: `./data/logs:/app/logs` для сервиса `backend`.
- OpenAPI: схема экспортируется в `docs/api/openapi.json` (`make openapi`),
  `npm run gen:api` читает файл (запущенный бэкенд не нужен).
- `.env.example`, `ruff` (dev-группа) + конфиг, правки стиля под ruff.
- `docs/architecture.md` — зафиксированные решения по разбору backlog.

Проверки: `ruff check .` — чисто; `manage.py check` — ок; `npm run gen:api` +
`npm run build` — ок.

## Следующий шаг

`apps.accounts`: `User` (AbstractUser), `Role`/`Permission`/`Page`/`UserRole`/
`RolePage`, JWT (`django-ninja-jwt`), `ApiToken` + `ApiTokenAuth`,
`/api/auth/login|refresh|logout|me`, throttle `login`, реестр permission-кодов.
Затем каркас фронта на Mantine 9 (layout, роутер из реестра страниц, логин).

## Открытые вопросы

- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить в `accounts`.

## Журнал сессий

- 17.12.2026 — разбор backlog и согласование архитектуры (вопросы-ответы),
  заложены `apps.core`, логирование, throttle, `.env.example`, `ruff`,
  экспорт OpenAPI в файл; `docs/architecture.md`.

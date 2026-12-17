# Архитектура eiee.dv.igps.ru — принятые решения

Документ фиксирует договорённости, принятые по итогам разбора `backlog.md`
(17.12.2026). При изменении решения — правим здесь, а не в переписке.

## 1. Стек

- **Бэк**: Django 6.1, django-ninja 1.8, PostgreSQL 16, uv. Схемы — `schemas.py`,
  эндпоинты — `api.py`, роутеры подключаются в `backend/config/api.py`.
- **Фронт**: React 19, Vite 8, TypeScript, react-router 7, react-query + openapi-fetch,
  zustand, react-hook-form + zod, Mantine 9 (UI-кит), TanStack Table 9 (таблицы),
  dnd-kit (drag-and-drop), dayjs (даты).
- **Типы фронта** генерируются из файла `docs/api/openapi.json` (не с живого сервера):
  `make openapi` → `cd frontend && npm run gen:api`. Файл схемы коммитится.

## 2. Приложения бэкенда (`backend/apps/`)

| Приложение       | Ответственность                                                           |
|------------------|---------------------------------------------------------------------------|
| `apps.core`      | миксины моделей, единый формат ошибок, пагинация/сортировка, экспорт XLSX |
| `apps.accounts`  | User, роли, права, страницы, JWT, API-токены, `/api/auth/me`              |
| `apps.personnel` | работники, обучающиеся, подразделения, группы/курсы                       |
| `apps.stroevki`  | строевые записки и категории отсутствия                                   |
| `apps.schedule`  | расписание занятий (источник — парсер Excel, файл позже)                  |
| `apps.journal`   | журнал оценок, исправления оценок                                         |
| `apps.testing`   | тесты, вопросы, попытки, результаты, импорт/экспорт Excel                 |

### apps.core (уже есть)

- `TimestampedModel` (`created_at`/`updated_at`), `ArchivedModel`
  (`is_archived`/`archived_at`) — абстрактные миксины.
- `errors.py`: `APIError(code, message, status_code, details)` + `register_exception_handlers(api)`.
  **Единый формат ошибки**: `{"code": "...", "message": "...", "details": ...}`
  для всех статусов >= 400 (включая 422 валидации, 401/403, 404, 429, 500).
- `pagination.py`: `paginate(queryset, page=..., page_size=...) -> (items, PageMeta)`;
  контракт `page`/`page_size`, по умолчанию 50, максимум 500. `PageMeta` — в `schemas.py`.
- `queryset.py`: `apply_ordering(qs, ordering, allowed=(...), default=...)` —
  сортировка только по белому списку полей, `-field` = убывание, несколько через запятую.
- `xlsx.py`: `build_xlsx(...)`, `xlsx_response(...)` на openpyxl (жирная шапка,
  автофильтр, закрепление, корректное имя файла с кириллицей).

## 3. Авторизация и права (реализовано в `apps.accounts`)

- Аутентификация — **локальные логины** (без AD/LDAP). Веб — JWT (`django-ninja-jwt`):
  access — 30 минут, refresh — 14 дней (`JWT_ACCESS_MINUTES`/`JWT_REFRESH_DAYS`).
  На MVP оба токена возвращаются в теле ответа `/api/auth/login` и хранятся на
  фронте в localStorage (zustand persist, ключ `eiee.auth.tokens`); middleware
  api-клиента подставляет `Authorization: Bearer`, при 401 один раз обновляет пару
  через `/api/auth/refresh` (single-flight) и повторяет запрос, при неудаче —
  очищает сессию. httpOnly-cookie — возможное усиление позже. Ротация:
  `/api/auth/refresh` выдаёт новую пару, старый refresh уходит в blacklist
  (`ninja_jwt.token_blacklist`); `/api/auth/logout` — blacklist refresh.
- **Единый заголовок** `Authorization: Bearer <...>` (`AppAuth`): три части через
  точку → JWT, иначе — персональный API-токен. Пользователь кладётся в `request.user`,
  для API-токена дополнительно `request.api_token`.
- **API-токены** (`ApiToken`): непрозрачный токен (`secrets.token_urlsafe(32)`),
  в БД только sha256-хеш + префикс для показа, `name`, `expires_at` (null = постоянный),
  `last_used_at` (пишется не чаще раза в 5 минут), `last_used_ip`, `revoked_at`,
  M2M `permissions` — если задан, сужает права пользователя (пересечение).
  Токен показывается один раз при создании. Деактивация пользователя отзывает токены.
- **RBAC с иерархией ролей**: `Role` (code, name, parent, M2M permissions/pages),
  `Permission`, `Page` (code, title, path, icon, order, is_active), `UserRole`.
  Роль наследует права и страницы всех предков по `parent`. Суперпользователь
  получает все права из реестра и все активные страницы.
- **Реестр permission-кодов — в коде** (`apps/accounts/permissions.py`: `Perm` +
  `PERMISSIONS`), страниц — `apps/accounts/pages.py`. `manage.py sync_rbac`
  переносит справочники в БД (устаревшие права удаляются, добавленные в админке
  страницы сохраняются). Новое право = константа + деплой; выдача прав — из админки.
- **Ручки**: `POST /api/auth/login`, `POST /api/auth/refresh`, `POST /api/auth/logout`,
  `GET /api/auth/me`, `GET|POST /api/auth/api-tokens`, `DELETE /api/auth/api-tokens/{id}`
  (мягкий отзыв). Все, кроме login/refresh, требуют токен; глобально `NinjaAPI(auth=AppAuth())`.
- **Вход** — `POST /api/auth/login` с `{login, password}`, где `login` — e-mail или телефон
  (`+7XXXXXXXXXX`, нормализуется из любого написания); вход по логину `username` не
  используется (решение 17.12.2026). E-mail обязателен и уникален (в нижнем регистре),
  телефон необязателен, но уникален и нормализуется к `+7` (`apps/accounts/phone.py`).
- `/api/auth/me` → `{id, username, full_name, email, phone, is_superuser, roles: [{code,name}],
  permissions: [code], pages: [{code,title,path,icon,order,group}]}` — меню и маршруты
  фронта строятся по `pages`.
- Проверка прав в коде: `require_permission(request, Perm.X)` → 403 `permission_denied`
  (учитывает сужение прав API-токеном). Доступы кешируются (эпоха RBAC в cache,
  сбрасывается сигналами при изменении ролей/прав/страниц/пользователей).

## 4. Лимиты, кэш, логи, окружение

- **Throttle** (ninja): `NINJA_DEFAULT_THROTTLE_RATES` в settings, scopes:
  `anon`, `auth`, `user`, `login` (10/min по умолчанию), `api_token`.
  Ответ 429 — в едином формате ошибок, с `details.retry_after`.
- **Кэш**: `CACHES` = LocMem по умолчанию; при заданном `REDIS_URL` — RedisCache
  (нужен на проде: у gunicorn несколько воркеров, LocMem не общий).
- **Логи**: консоль (docker logs) + `backend/logs/app.log` (TimedRotatingFileHandler,
  сутки, 14 файлов, UTF-8). Папка логов задаётся `LOG_DIR`, в docker проброшена
  `./data/logs:/app/logs`. Черновик получения логов по API — раздел 7.
- **Часовой пояс**: `TIME_ZONE` из env (по умолчанию UTC); в БД — UTC.
- **IP клиента** для throttle/логов: `NINJA_NUM_PROXIES` (по умолчанию 1 — nginx).
- `.env.example` в корне репозитория — копия для новых окружений.
- `MEDIA_ROOT` — на хосте вне контейнера (`./data/media:/app/media`), `STATIC` — так же.
- `ruff` — линтер/форматтер бэка (dev-группа, `ruff check .` / `ruff format`).

### Тесты (вариант B)

- Бэк: `pytest` + `pytest-django` + `factory-boy` (dev-группа). Запуск:
  `cd backend && .venv\Scripts\python.exe -m pytest --reuse-db` (или `--create-db`,
  если схема тестовой БД устарела; без `--create-db` pytest может спросить
  подтверждение удаления тестовой БД).
- Тестовые настройки — `config/settings/test.py` (MD5-хешер паролей — быстро).
  Тестовая БД — Postgres `test_dv_igps_db` (создаётся/удаляется автоматически).
- Общие фикстуры — `backend/conftest.py` (очистка cache) и
  `apps/accounts/tests/conftest.py` (`user`, `login` — вход через API).
- Фронт: `vitest` + RTL — когда появится код фронта; E2E (Playwright) — 2–3
  сценария ближе к сдаче. CI (GitHub Actions) — после первых тестов.

## 5. Модули

### personnel — личный состав (~300 человек)

- Три категории — **отдельные таблицы** со своим набором полей: курсанты, сотрудники,
  работники. Модели — `Cadet`, `Employee`, `Worker` (реализовано).
- Общие поля (во всех категориях) — абстрактный миксин `PersonBase`: ФИО и дата рождения
  обязательны; необязательны — место рождения, пол, должность, телефон, паспорт
  (серия, номер, код подразделения, кем выдан, дата выдачи), СНИЛС, ИНН, прописка,
  место проживания, эл. почта.
- Доп. миксин `UniformedPerson` — только для сотрудников и курсантов (работникам не
  нужен): звание (выбор из списка), личный номер, номер удостоверения.
- Курсант дополнительно: группа (FK `Group`; курс 1–4 — свойство группы, курс
  курсанта = `group.course`), номер и дата приказа о зачислении, от кого поступил,
  с кем заключил контракт.
- Сотрудник дополнительно: номер и дата приказа о назначении на должность.
- Работник — только общие поля.
- `Department` (подразделение) — справочник; `Group` — группа → курс 1–4.
  Привязка подразделения к людям/группам — при реализации строевок.
- Решения по открытым вопросам (17.12.2026): звание — фиксированный список choices
  (`Rank`), ФИО — одной строкой (`full_name`), уникальность личного номера/телефона/
  СНИЛС/ИНН не требуется, перевод между категориями не отражается; телефон в
  personnel — обычный текст (нормализация `apps.accounts` не используется).
  Полный перечень полей — `docs/backlog.md`, раздел «личный состав — структура
  данных (17.12.2026)».
- Учётка и человек — **разные сущности**: `User` ≠ `Cadet`/`Employee`/`Worker`; учётки
  у большинства обучающихся может не быть. Связь — `OneToOne(..., null=True)`.
- Данные заводятся вручную (стартово — сами; затем руководители подразделений или
  выделенный работник). Разовый экспорт для разработки — по возможности.
- Табличные страницы: серверные фильтры по колонкам, поиск (`icontains` по ФИО +
  GIN-индекс pg_trgm; `TrigramExtension` в миграции `personnel.0001`),
  сортировка (`apply_ordering`), пагинация (`paginate`).
- API `/api/personnel/*` (пока только чтение, право `personnel.view`): списки
  курсантов/сотрудников/работников с поиском/фильтрами (звание, пол, группа,
  курс), карточки по id, справочники (`/options`, `/groups`, `/departments`).
  Изменение данных — в админке; CRUD из веба — по мере надобности.
- Страницы фронта «Личный состав»: три пункта в раскрывающейся группе меню
  «Личный состав» (`Page.group`) — «Курсанты» (`/personnel/cadets`), «Сотрудники»,
  «Работники»; на странице — панель фильтров и `DataTable` с серверными
  пагинацией/сортировкой (`entities/personnel` — хуки и типы), переключателя
  категорий внутри страницы нет (раздел выбирается в меню).

### stroevki — строевые записки

- `Stroevka` (дата, тип: до занятий / после / дополнительная, подразделение, автор,
  статус), `StroevkaEntry` (человек, категория, комментарий).
- `AbsenceCategory`: `name`, `for_employees`/`for_students`, `requires_comment`,
  `order`, `is_active`, `is_system` (системные не удаляются).
- **Клонирование** из прошлой строевки (тот же набор людей/категорий) — обязательная
  функция с первого релиза.
- **Экспорт — гибкий**: не только «за все подразделения», а выбор подразделений,
  периода, типа строевки, фильтр по категориям; «все подразделения» — частный случай.
- Привязка к занятиям/расписанию — отложена до появления расписания.

### schedule + journal — расписание и журнал оценок

- Расписание: `Lesson` (дата, номер пары, группа, дисциплина, преподаватель).
  Импорт — **парсер Excel** (шаблон/файл появятся позже).
- Журнал: `Mark(student, lesson, value | absence_category)` — нормализованные строки,
  не JSON-матрица; на фронте собирается в таблицу.
- **Исправление оценки**: первичная оценка не затирается. Модель — цепочка исправлений
  (`MarkCorrection`: `mark`, `old_value`, `new_value`, `corrected_by`, `corrected_at`,
  `reason`); в журнале показывается итоговая оценка, след остаётся. Позже — право
  исправлять только преподавателю/по праву `journal.correct`.
- **Отчёты**: с самого начала проектировать БД под гибкие выгрузки (сводки по
  студенту/группе/периоду/дисциплине; «сколько двоек за месяц»).

### testing — тесты

- `Test`: `status` (draft/published/archived), категория, `time_limit`, `attempts_limit`,
  шкала оценок. `Question`: типы single/multiple/ordering. `AnswerOption`: `is_correct`,
  эталонный порядок. Ранжирование — эталонный порядок вариантов.
- **Шкала оценок** — `GradeRule(test, min_percent, grade)`; поддерживаются все три
  варианта: 100-процентная, 2–5 и зачёт/незачёт (оба — от процента правильных).
- Рандомизация вариантов — на сервере, при старте попытки сохраняется **снапшот**
  (`AttemptQuestion`/`AttemptOption`).
- Импорт из Excel по шаблону (openpyxl) → черновик; ошибки по строкам в `details`.
- Результаты: краткий и расширенный экспорт XLSX, разные права.
- Защита: выдача вопросов по одному, `user-select: none`, блокировка Ctrl+C/P/S,
  Fullscreen API, watermark (ФИО + время + ID попытки), события `blur`/`visibilitychange`/
  `PrintScreen` пишутся в попытку как «нарушения» для преподавателя, серверный контроль
  времени/попыток, одноразовый токен попытки. Скриншоты на 100% не блокируются.
- Нагрузка: 300 человек, 50–100 тестов/год, ~30 прохождений на тест, ~2 попытки.

## 6. Внешний API и выгрузка SQL

- Внешний API — те же роутеры, доступ через `ApiTokenAuth` (заголовок `Bearer`).
  Потребители: Excel-макросы и скрипты; часть — только чтение, часть — чтение+запись.
  Персональные данные отдаются только при наличии права.
- **Выгрузка SQL**: раз в день, `pg_dump` → `.sql.gz`. Приёмники:
  **сетевая папка** (SMB, 192.168.x.x) — основной; **S3** — альтернатива.
  Реализация: management-команда `dump_db` + cron (на хосте или сервис в compose);
  параметры — в `.env`, ротация и лог результата.

## 7. Логи по API (черновик)

- Файловые логи пишутся в `LOG_DIR` (см. §4). API-эндпоинт «скачать/посмотреть лог»
  (право `system.logs.view`) читает файлы из `LOG_DIR` (список файлов + хвост/фильтр
  по уровню/дате). Доступ — только после реализации авторизации.
- Альтернатива/дополнение: `logging.Handler`, пишущий важные события в таблицу
  (например, `AuditLog`) — тогда API читает БД. Решение примем при реализации accounts.

## 8. Фронтенд

- Слои FSD: `app/`, `pages/`, `widgets/`, `features/`, `entities/`, `shared/`
  (алиасы `@app`, `@pages`, `@widgets`, `@features`, `@entities`, `@shared` в
  `vite.config.ts` и tsconfig; `@` → `src`).
- Каркас (готов): `app/providers` (MantineProvider + тема, DatesProvider ru,
  ModalsProvider, Notifications, QueryClient); `app/router` — `pagesRegistry`
  (`page.code` → lazy-страница), маршруты строятся по `pages` из `/api/auth/me`,
  `RequireAuth` (без токена → `/login?next=...`), путь из реестра без доступа → 403,
  прочие → 404; `widgets/app-layout` (AppShell: шапка, меню разделов, меню
  пользователя; страницы с одинаковым `Page.group` собираются в раскрывающуюся
  группу меню — `menuSections`). Страницы: `login`, `profile`, три страницы
  личного состава, заглушки разделов.
- Авторизация на фронте: `shared/api/tokens.ts` (zustand + persist),
  `shared/api/refresh.ts` + `authMiddleware` (Bearer, повтор после refresh),
  `entities/session` (`useMe`, `hasPermission`, `hasPage`, `sortedPages`);
  форма входа — `features/login` (react-hook-form + zod), выход — `features/logout`.
- UI: **Mantine 9** (core, hooks, dates, notifications, modals) + **TanStack Table 9**
  (обёртка `shared/ui/DataTable`: серверные пагинация и сортировка, `ordering` API
  ↔ TanStack — `shared/lib/ordering`) + **dnd-kit** (ранжирование ответов) +
  **dayjs** (ru locale). PostCSS-пресет Mantine (`postcss.config.cjs`); SCSS
  (sass-embedded) с автоимпортом `src/styles/variables.scss` сохранён.
  Иконки — `@tabler/icons-react`, соответствие `Page.icon` → иконка — `shared/lib/icons.tsx`.
- Ошибки API — единого формата (`shared/api/errors.ts` парсит `{code, message, details}`).
- Тесты фронта — vitest + React Testing Library (`npm test`), setup — `src/test/setup.ts`.
- Мобильная адаптация — по возможности; приоритет: строевки, тесты, личный состав.

## 9. Порядок работ

1. Фундамент: `apps.accounts` (User, RBAC, JWT, API-токены, `/api/auth/me`) + каркас
   фронта (Mantine, layout, роутер из реестра страниц, логин).
2. `personnel` — люди/подразделения/группы.
3. `stroevki`.
4. `schedule` + `journal`.
5. `testing`.
6. Параллельно: выгрузка SQL, внешний API.

# HANDOFF — состояние работ

Обновлено: 17.12.2026

> Только актуальное состояние. Всё завершённое переносится в `docs/HISTORY.md`
> (архив, в `.clineignore`) — этот файл не раздуваем.
> Краткие справочники для быстрого старта: `docs/BACKEND.md`, `docs/FRONTEND.md`.

## Сейчас

- Бэкенд: `apps.core`, `apps.accounts` (User, RBAC, JWT + API-токены,
  `/api/auth/*`) и `apps.personnel` (личный состав) готовы; 124 pytest-теста.
- Фронтенд: каркас на Mantine 9 + TanStack Table 9 готов — провайдеры
  (Mantine/QueryClient/Router/Dates/Modals/Notifications), `AppShell` с меню из
  `GET /api/auth/me`, страница входа (react-hook-form + zod), реестр
  `pagesRegistry` + guard по `page.code`/`permissions`, слои FSD
  (`app/pages/widgets/features/entities/shared`), `shared/ui/DataTable`
  (серверные пагинация/сортировка), страницы «Личный состав». 53 vitest-теста
  (включая интеграционные `src/app/App.test.tsx` про выход и стартовый лоадер,
  `pages/login/ui/LoginPage.test.tsx` про недоступный бэкенд); build и eslint чистые.
- Ошибки связи: `shared/api/errorMiddleware` превращает сетевые сбои и «не наши»
  ответы (пустой 500 от Vite-прокси, HTML 502 от nginx) в единый формат
  `{code, message, details}` (`network_error` / `server_unavailable`), поэтому
  форма входа и любые другие запросы показывают понятный текст, а не тишину
  или сырой HTML (раньше пустой 500 давал «успешный» вход с `data: undefined`).
- Личный состав (`apps.personnel`): три таблицы — `Cadet`, `Employee`, `Worker`
  (общие поля `PersonBase`; звание, личный номер и номер удостоверения —
  `UniformedPerson` только у курсантов и сотрудников), справочники `Department`,
  `Group` (курс 1–4 — свойство группы, курс курсанта = `group.course`), админка
  (fieldsets, поиск, фильтры, autocomplete групп). Решения 17.12.2026: звание —
  choices `Rank` (список в коде), ФИО одной строкой, уникальность личного
  номера/телефона/СНИЛС/ИНН не требуется, перевод между категориями не
  отражаем, телефон в personnel — обычный текст (`PhoneField` не переиспользуем).
  Поиск по ФИО — `icontains` + GIN pg_trgm (`django.contrib.postgres`,
  миграция `personnel.0001` ставит `TrigramExtension` — доверенное расширение
  PG 13+, ставится владельцем БД).
- API `/api/personnel/*` (пока только чтение, право `personnel.view`): списки
  `/cadets`, `/employees`, `/workers` (поиск по ФИО, фильтры звание/пол/группа/
  курс, `ordering` по белому списку, `page`/`page_size`), карточки по id,
  справочники `/options`, `/groups`, `/departments`. Данные заводятся в админке.
- Личный состав на фронте — три страницы в раскрывающейся группе меню «Личный
  состав»: «Курсанты» (`/personnel/cadets`), «Сотрудники» (`/personnel/employees`),
  «Работники» (`/personnel/workers`); переключателя категорий на странице нет,
  заголовок = название категории. Группа меню — поле `Page.group` в бэкенде
  («Личный состав» у трёх страниц), `menuSections` (`entities/session`) собирает
  группу, `AppNavbar` рендерит раскрывающийся `NavLink` (раскрыт на активной
  странице). Панель фильтров (поиск по ФИО с debounce 300 мс, звание, пол, курс,
  группа), `DataTable`, prefetch справочников + первой страницы на каждой
  странице, guard `permissions: ['personnel.view']`. UI проверен в Edge (десктоп +
  мобильная эмуляция 390×844, 16/16 проверок).
- Dev-БД: миграции `accounts.0003` (`Page.group`) и `personnel.0002` (подписи
  званий в `Rank` — «вн. сл.», добавлены старшина, генерал-лейтенант,
  генерал-полковник) применены; `sync_rbac` выполнен (право `personnel.view`
  добавлено ранее — ролям выдаётся в админке, суперпользователь получает все
  права реестра сам), устаревшая страница `personnel` удалена, заведены три
  страницы с группой «Личный состав».
- Стартовый лоадер на весь экран держится, пока профиль и первая страница (чанк + `prefetch`)
  не готовы — каркас появляется сразу с готовой страницей, без «прыжка» спиннера.
- Токены: JWT в localStorage (zustand persist, ключ `eiee.auth.tokens`);
  `authMiddleware` подставляет Bearer и при 401 один раз обновляет пару
  через `/api/auth/refresh` и повторяет запрос.
- Выход из системы исправлен: сессия сбрасывается сразу (токены + кеш запросов),
  `POST /api/auth/logout` уходит вдогонку (подробности — `docs/FRONTEND.md`).
- Тёмная тема: переключатель в шапке, выбор в localStorage (`eiee.color-scheme`),
  по умолчанию — как в системе (`auto`); inline-скрипт в `index.html` без вспышки.
- Версия для слабовидящих: переключатель в шапке (панель настроек) — вкл/выкл,
  размер шрифта (обычный/крупный/очень крупный), контраст (чёрным по белому /
  белым по чёрному); хранится в `eiee.a11y`.
- Авторизация: вход **по e-mail или телефону** (`POST /api/auth/login` →
  `{login, password}`); e-mail обязателен и уникален (нижний регистр), телефон
  необязателен, уникален и нормализуется к `+7XXXXXXXXXX`; `/api/auth/me` отдаёт
  `phone`. Логин `username` — внутренний (админка, `issue_api_token`), для входа
  не используется. UI проверен в Edge (десктоп + мобильная эмуляция).
- Dev-БД: миграции применены (в т.ч. `0002` — телефон + уникальный e-mail),
  `sync_rbac` выполнен; суперпользователь `rs1ow` (`dv_ok@igps.ru`) — входить по
  e-mail. Новый суперпользователь: `manage.py createsuperuser` (спросит e-mail).

## Следующий шаг

1. `apps.stroevki`: строевые записки и категории отсутствия (`docs/architecture.md`
   §5) — `Stroevka` (тип: до/после занятий, дополнительная), `StroevkaEntry`,
   `AbsenceCategory` (категории для работников и обучающихся, `requires_comment`,
   системные), клонирование прошлой строевки, гибкий экспорт XLSX. Права уже
   заведены (`stroevki.create`, `stroevki.export`, `stroevki.export_all`).

## Открытые вопросы

- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить при реализации.
- Подтверждение e-mail и восстановление пароля — нужно ли и когда.
- Личный состав: редактирование из веба (сейчас просмотр, данные — в админке) —
  нужно ли и когда; привязка подразделений (`Department`) к людям/группам —
  уточнить при реализации строевок (сейчас `Department` — справочник без FK).

## Шпаргалка

- тесты бэка: `cd backend && .venv\Scripts\python.exe -X utf8 -m pytest --reuse-db`
  (`--create-db` после смены миграций)
- линтер бэка: `cd backend && .venv\Scripts\ruff.exe check .`
- фронт: `cd frontend && npm test` (vitest), `npm run lint`, `npm run build`.
  ⚠️ Лимит инструмента — 30 с на вызов, поэтому связка `npm test && npm run lint`
  (и с `npm run build`) не укладывается: запускать **в фоне с логом**
  (`cd frontend && cmd /c "start /b npm test > %TEMP%\fe.log 2>&1"`, подождать,
  затем `type %TEMP%\fe.log`) или отдельными вызовами
- схема → типы: `make openapi` (на Windows без make:
  `cd backend && .venv\Scripts\python.exe -X utf8 manage.py export_openapi_schema
  --api config.api.api --output ../docs/api/openapi.json --indent 2`),
  затем `cd frontend && npm run gen:api && npm run build`
- права/страницы в БД: `manage.py sync_rbac` (после деплоя — обязательно: новые
  права из кода добавляются в БД; выдача ролям — в админке); токен вручную:
  `manage.py issue_api_token <логин> --name "..."`
- после правки моделей/прав: `migrate` (dev-БД), затем `sync_rbac`, затем экспорт
  OpenAPI → `npm run gen:api`
- браузерная проверка UI: `%TEMP%\pw_igps` — `node check.mjs` (тема/a11y),
  `node login.mjs` (вход), `node menu.mjs` (меню и страницы личного состава),
  `node network.mjs` (ошибки связи); нужен запущенный `npm run dev` (5173)



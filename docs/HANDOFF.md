# HANDOFF — состояние работ

Обновлено: 17.12.2026

> Только актуальное состояние. Всё завершённое переносится в `docs/HISTORY.md`
> (архив, в `.clineignore`) — этот файл не раздуваем.
> Краткие справочники для быстрого старта: `docs/BACKEND.md`, `docs/FRONTEND.md`.

## Сейчас

- Бэкенд: `apps.core` и `apps.accounts` (User, RBAC, JWT + API-токены,
  `/api/auth/*`) готовы; 81 pytest-тест.
- Фронтенд: каркас на Mantine 9 + TanStack Table 9 готов — провайдеры
  (Mantine/QueryClient/Router/Dates/Modals/Notifications), `AppShell` с меню из
  `GET /api/auth/me`, страница входа (react-hook-form + zod), реестр
  `pagesRegistry` + guard по `page.code`/`permissions`, слои FSD
  (`app/pages/widgets/features/entities/shared`), `shared/ui/DataTable`
  (серверные пагинация/сортировка). 37 vitest-тестов (включая интеграционный
  `src/app/App.test.tsx` про выход и стартовый лоадер); build и eslint чистые.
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

1. Модуль `apps.personnel`: три категории личного состава — курсанты, сотрудники,
   работники (отдельные таблицы; общие поля + миксин «звание / личный номер / номер
   удостоверения» для курсантов и сотрудников; перечень полей — `docs/backlog.md`,
   решение — `docs/architecture.md` §5). Модели + API с серверными
   фильтрами/сортировкой/пагинацией → страница «Личный состав»
   на `shared/ui/DataTable`.

## Открытые вопросы

- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить при реализации.
- Подтверждение e-mail и восстановление пароля — нужно ли и когда.
- Личный состав: звание — справочник или choices; ФИО — тремя полями или строкой;
  уникальность личного номера/телефона/СНИЛС/ИНН; перевод между категориями
  (подробнее — `docs/backlog.md`).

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
- права/страницы в БД: `manage.py sync_rbac`; токен вручную:
  `manage.py issue_api_token <логин> --name "..."`



# HANDOFF — состояние работ

Обновлено: 17.12.2026

> Только актуальное состояние. Всё завершённое переносится в `docs/HISTORY.md`
> (архив, в `.clineignore`) — этот файл не раздуваем.
> Краткие справочники для быстрого старта: `docs/BACKEND.md`, `docs/FRONTEND.md`.

## Сейчас

- Бэкенд: `apps.core` и `apps.accounts` (User, RBAC, JWT + API-токены,
  `/api/auth/*`) готовы; 42 pytest-теста.
- Фронтенд: каркас на Mantine 9 + TanStack Table 9 готов — провайдеры
  (Mantine/QueryClient/Router/Dates/Modals/Notifications), `AppShell` с меню из
  `GET /api/auth/me`, страница входа (react-hook-form + zod), реестр
  `pagesRegistry` + guard по `page.code`/`permissions`, слои FSD
  (`app/pages/widgets/features/entities/shared`), `shared/ui/DataTable`
  (серверные пагинация/сортировка). 25 vitest-тестов (включая интеграционный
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
  белым по чёрному); хранится в `eiee.a11y`. 35 vitest-тестов; UI проверен в Edge
  (десктоп + мобильная эмуляция).
- Dev-БД: миграции применены, `sync_rbac` выполнен; суперпользователя нет —
  создать `manage.py createsuperuser` (нужен для входа во фронт).

## Следующий шаг

1. Авторизация по e-mail и телефону: бэкенд (e-mail обязателен и уникален,
   телефон — по желанию, нормализуется к `+7XXXXXXXXXX` и уникален; вход только
   по e-mail или телефону — логин не используется) + форма входа на фронте.
2. Модуль `apps.personnel` (люди, подразделения, группы/курсы): модели + API
   с серверными фильтрами/сортировкой/пагинацией → страница «Личный состав»
   на `shared/ui/DataTable`.

## Открытые вопросы

- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить при реализации.

## Шпаргалка

- тесты бэка: `cd backend && .venv\Scripts\python.exe -X utf8 -m pytest --reuse-db`
  (`--create-db` после смены миграций)
- линтер бэка: `cd backend && .venv\Scripts\ruff.exe check .`
- фронт: `cd frontend && npm test` (vitest), `npm run lint`, `npm run build`
- схема → типы: `make openapi`, затем `cd frontend && npm run gen:api && npm run build`
- права/страницы в БД: `manage.py sync_rbac`; токен вручную:
  `manage.py issue_api_token <логин> --name "..."`



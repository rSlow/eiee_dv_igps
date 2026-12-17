# HANDOFF — состояние работ

Обновлено: 17.12.2026

> Только актуальное состояние. Всё завершённое переносится в `docs/HISTORY.md`
> (архив, в `.clineignore`) — этот файл не раздуваем.

## Сейчас

- Бэкенд: `apps.core` и `apps.accounts` (User, RBAC, JWT + API-токены,
  `/api/auth/*`) готовы; 42 pytest-теста.
- Фронтенд: каркас на Mantine 9 + TanStack Table 9 готов — провайдеры
  (Mantine/QueryClient/Router/Dates/Modals/Notifications), `AppShell` с меню из
  `GET /api/auth/me`, страница входа (react-hook-form + zod), реестр
  `pagesRegistry` + guard по `page.code`/`permissions`, слои FSD
  (`app/pages/widgets/features/entities/shared`), `shared/ui/DataTable`
  (серверные пагинация/сортировка). 22 vitest-теста; build и eslint чистые.
- Токены: JWT в localStorage (zustand persist, ключ `eiee.auth.tokens`);
  `authMiddleware` подставляет Bearer и при 401 один раз обновляет пару
  через `/api/auth/refresh` и повторяет запрос.
- Dev-БД: миграции применены, `sync_rbac` выполнен; суперпользователя нет —
  создать `manage.py createsuperuser` (нужен для входа во фронт).

## Следующий шаг

Модуль `apps.personnel` (люди, подразделения, группы/курсы): модели + API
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



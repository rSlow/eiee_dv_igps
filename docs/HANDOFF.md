# HANDOFF — состояние работ

Обновлено: 17.12.2026

> Только актуальное состояние. Всё завершённое переносится в `docs/HISTORY.md`
> (архив, в `.clineignore`) — этот файл не раздуваем.

## Сейчас

- Бэкенд: `apps.core` и `apps.accounts` (User, RBAC, JWT + API-токены,
  `/api/auth/*`) готовы; 42 pytest-теста. Последний коммит — `0cfbf65`.
- Фронтенд: только каркас Vite + TS + openapi-клиент. Mantine 9, TanStack Table 9,
  dnd-kit, dayjs ещё не установлены.
- Dev-БД: миграции применены, `sync_rbac` выполнен; суперпользователя нет —
  создать `manage.py createsuperuser`.

## Следующий шаг

Каркас фронта на Mantine 9: провайдеры (Mantine, QueryClient, Router), `AppShell`
с меню из `GET /api/auth/me`, страница логина (react-hook-form + zod), реестр
страниц `pagesRegistry` + guard по `page.code`/`permissions`, слои FSD
(`app/pages/widgets/features/entities/shared`), `shared/ui/DataTable` на TanStack Table.
Затем — `apps.personnel`.

## Открытые вопросы

- Шаблон Excel-файла расписания (файл будет позже).
- Приёмники выгрузки SQL: сетевая папка (SMB) + S3 — параметры в `.env`
  (уточнить адрес/учётку).
- Логи по API: файлы из `LOG_DIR` или таблица аудита — решить при реализации.

## Шпаргалка

- тесты: `cd backend && .venv\Scripts\python.exe -X utf8 -m pytest --reuse-db`
  (`--create-db` после смены миграций)
- линтер: `cd backend && .venv\Scripts\ruff.exe check .`
- схема → типы: `make openapi`, затем `cd frontend && npm run gen:api && npm run build`
- права/страницы в БД: `manage.py sync_rbac`; токен вручную:
  `manage.py issue_api_token <логин> --name "..."`



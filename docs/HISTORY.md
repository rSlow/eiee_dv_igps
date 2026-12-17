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

## 17.12.2026 — каркас фронтенда (Mantine 9, TanStack Table 9)

- Зависимости: `@mantine/core|hooks|dates|notifications|modals` 9.9, `@tanstack/react-table` 9.3,
  `@dnd-kit/core|sortable|utilities`, `dayjs`, `@tabler/icons-react`; dev — `postcss`,
  `postcss-preset-mantine`, `postcss-simple-vars`, `vitest`, `@testing-library/react`,
  `@testing-library/jest-dom`, `jsdom`. PostCSS-пресет Mantine (`postcss.config.cjs`),
  SCSS-обвязка (автоимпорт `variables.scss`) сохранена.
- FSD-структура `src/app|pages|widgets|features|entities|shared`, алиасы `@app`…`@shared`;
  tsconfig переведён на `noEmit` (без эмиссии .d.ts рядом с исходниками).
- Авторизация: zustand-persist токенов в localStorage, `authMiddleware` (Bearer + повтор
  после refresh), `entities/session` (`useMe`, права/страницы), `features/login` (RHF + zod),
  `features/logout`.
- Роутинг: `pagesRegistry` (code → lazy-страница), маршруты из `pages` `/api/auth/me`,
  `RequireAuth`, 403/404; `AppShell` с меню и меню пользователя. Страницы: login, profile,
  заглушки personnel/stroevki/journal/tests/testing.
- `shared/ui/DataTable` на TanStack Table 9 (серверные пагинация/сортировка), `shared/lib/ordering`
  (ordering ↔ SortingState), `shared/api/errors` (единый формат ошибок).
- Тесты: vitest + RTL, 22 шт.; `npm run build`, `npm run lint` — чисто.

## 17.12.2026 — фикс выхода, справочники по фронту/бэку

- Кнопка «Выйти» не работала: per-call `onSettled` у `useMutation` react-query вызывается
  только у observer'а с живыми подписчиками, а компонент размонтировался при `navigate`
  раньше ответа сервера. Переписано: немедленный сброс сессии (токены + `queryClient.clear()`)
  и фоновый `POST /api/auth/logout` с явным `Authorization`.
- Интеграционный тест `src/app/App.test.tsx` (2 сценария выхода: профиль и меню пользователя),
  всего 24 vitest-теста.
- Добавлены `docs/BACKEND.md` и `docs/FRONTEND.md` — краткие справочники (карта кода,
  контракты, грабли Mantine 9 / TanStack Table 9 / openapi-fetch / react-query / vitest).
- В `docs/backlog.md` занесены: тёмная тема, версия для слабовидящих, вход по e-mail/телефону (+7).

## 17.12.2026 — центрирование загрузчика внутри AppShell

- `FullScreenLoader` получил `variant`: `viewport` (100dvh, до каркаса) и `content` —
  для области контента `AppShell.Main` (высота `100dvh` минус шапка и отступы через
  CSS-переменные AppShell). Устранён сдвиг спиннера вниз-вправо и лишняя прокрутка.

## 17.12.2026 — единый стартовый лоадер (без «прыжка»)

- Реестр страниц вместо `lazy`/`Suspense` отдаёт загрузчик `load` (+ опциональный
  `prefetch(queryClient)` для данных страницы); `app/router/pageLoader.ts` кеширует компоненты.
- `AppRoutes` держит полноэкранный лоадер, пока профиль и страница текущего адреса не готовы:
  каркас и готовая страница появляются одним шагом; при переходах внутри приложения каркас
  не снимается (`booted`-защёлка, `PageOutlet` показывает content-лоадер при догрузке чанка).
- Тест на задержанный `/api/auth/me` (каркаса нет, пока профиль не загружен) — 25 тестов.

## 17.12.2026 — меню пользователя на мобильных

- Баг: первый тап открывает меню, после закрытия повторно меню не видно. Причина:
  Floating UI `hide()` помечал кнопку-референс в `AppShell.Header` (`transform`) скрытой →
  `referenceHidden` → Mantine вешал на дропдаун `display: none` (в DOM есть, не видно).
  Решено `hideDetached={false}` у `Menu` в `UserMenu` (проверено Playwright/Edge, тач-эмуляция).
- Заголовок в шапке на узких экранах обрезается многоточием (`minWidth: 0; flex: 1` у левой
  группы, `nowrap + ellipsis` у `Title`) — больше не вылезает из 56px шапки.

## 17.12.2026 — тёмная тема и версия для слабовидящих (фронт)

- `app/providers/colorScheme.ts` — `localStorageColorSchemeManager` с ключом
  `eiee.color-scheme`, `defaultColorScheme="auto"`; inline-скрипт в `index.html`
  применяет тему до загрузки бандла.
- `features/color-scheme/ColorSchemeToggle` — переключатель темы в шапке.
- `features/accessibility` — `a11yStore` (zustand persist, `eiee.a11y`: enabled,
  fontSize normal|large|xlarge, contrast bw|wb), `A11ySync` (атрибуты `data-a11y*`
  на `<html>`), `AccessibilityToggle` (Popover в шапке).
- `styles/a11y.css` — масштаб шрифта (112.5%/125%) и контрастные схемы через
  переопределение корневых переменных Mantine; в a11y-режиме `forceColorScheme`
  в `AppProviders` (bw→light, wb→dark), переключатель темы скрывается.
- Тесты: +8 vitest (итого 35); браузерная проверка Edge/playwright-core — 18/18
  (десктоп + мобильная эмуляция 390×844, сохранение после перезагрузки).

## 17.12.2026 — вход по e-mail и телефону (бэк + фронт)

- Согласовано: вход по логину убираем — только e-mail или телефон; e-mail обязателен,
  телефон — по желанию.
- `apps/accounts/phone.py` — `normalize_phone` (`+7 (999) 123-45-67`, `8 999…`,
  `9991234567` → `+79991234567`; буквы/мусор — `InvalidPhoneError`);
  `apps/accounts/fields.py` — `PhoneField` (нормализация в `to_python` и `pre_save`,
  пустое → NULL).
- `User`: `email` обязателен и уникален (нижний регистр в `clean()/save()`),
  `phone` — `PhoneField(null, blank, unique)`. Миграция `0002` + data-шаг
  нормализации существующих e-mail.
- `POST /api/auth/login`: `{login, password}`, `login` — e-mail или телефон
  (`find_user_by_login` в `services.py`); единый 401 `invalid_credentials`
  с выравниванием времени ответа; `/api/auth/me` отдаёт `phone`.
- Админка: `phone` рядом с e-mail (fieldsets, list_display, search, add_fieldsets).
- Фронт: форма входа — поле «E-mail или телефон», `loginSchema` с trim, payload
  `{login, password}`; профиль показывает телефон; типы из обновлённой схемы.
- Тесты: pytest 81 (+23), vitest 37 (+2); браузерная проверка формы входа в Edge — 5/5.

## 17.12.2026 — `apps.personnel`: личный состав (модели, API, страница)

- Решения по открытым вопросам (17.12.2026): звание — choices (`Rank`), ФИО —
  одной строкой, уникальность личного номера/телефона/СНИЛС/ИНН не нужна,
  перевод между категориями (курсант → сотрудник) не отражается; телефон в
  personnel — обычный `CharField` (`PhoneField` из accounts не переиспользуем).
- Модели: `Department`, `Group` (курс 1–4 — свойство группы), миксины
  `PersonBase` (общие поля; `user` — необязательный `OneToOne` с %(class)s) и
  `UniformedPerson` (звание, личный номер, номер удостоверения), `Cadet`
  (+ группа, приказ о зачислении, от кого поступил, контракт), `Employee`
  (+ приказ о назначении на должность), `Worker` (только общие поля).
  GIN-индексы pg_trgm по ФИО, миграция `personnel.0001` с `TrigramExtension`,
  `django.contrib.postgres` в `INSTALLED_APPS`.
- Право `personnel.view` (`Perm.PERSONNEL_VIEW`) + `sync_rbac`.
- API `/api/personnel/*` (только чтение, `require_permission`): списки `/cadets`,
  `/employees`, `/workers` — поиск по ФИО (`icontains`), фильтры (звание, пол,
  группа, курс), `ordering` по белым спискам, `page`/`page_size` + `PageMeta`;
  карточки по id; справочники `/options`, `/groups`, `/departments`.
- Админка: 5 разделов, fieldsets (личные данные / документы / контакты /
  учётная запись), поиск, фильтры, `autocomplete_fields` для групп.
- Фронт: `entities/personnel` (типы, хуки `useCadets/useEmployees/useWorkers/
  usePersonnelOptions`, `queryOptions` для prefetch), страница «Личный состав» —
  `SegmentedControl` категорий, панель фильтров (поиск с `useDebouncedValue` 300 мс,
  звание, пол, курс, группа), `DataTable`, сброс фильтров, смена страницы/сортировки
  со сбросом на 1-ю; prefetch в `pagesRegistry`, guard `permissions: ['personnel.view']`.
- Тесты: pytest 122 (+41: модели, API, админка), vitest 41 (+4), браузерная
  проверка Edge/playwright-core — 13/13 (вкладки, поиск, фильтр, сброс, сортировка,
  мобильная эмуляция 390×844 без переполнения). Миграция и `sync_rbac` применены
  к dev-БД; OpenAPI и типы фронта перегенерированы.

## 17.12.2026 — индикация ошибок связи (бэкенд недоступен)

- Причина: при упавшем бэкенде прокси Vite отвечает 500 с пустым телом →
  `openapi-fetch` возвращает `{error: undefined}`, `openapi-react-query` не
  бросает ошибку, мутация входа «успешна» с `data: undefined` — форма молчала;
  nginx при этом отдаёт 502 с HTML-страницей (в алерт попал бы HTML).
- `shared/api/errorMiddleware.ts`: `onError` (fetch reject → `503 network_error`,
  `AbortError` не трогаем) и `onResponse` (`normalizeErrorResponse`: ответы >= 400
  не в формате `{code, message, details}` → JSON: 5xx — `server_unavailable`,
  прочие — `http_error` со статусом в тексте); подключён в `client.ts` до
  `authMiddleware`, чтобы нормализация отрабатывала последней (в т.ч. на ответе
  после повтора через refresh). Ответы нашего API проходят как есть.
- `errors.ts`: константы кодов/текстов (`NETWORK_ERROR_*`, `SERVER_UNAVAILABLE_*`),
  `getErrorMessage` для `TypeError` (fetch не выполнился) даёт «Нет связи с сервером…».
- Тесты: `errorMiddleware.test.ts` (7), `errors.test.ts` (+1), интеграционный
  `pages/login/ui/LoginPage.test.tsx` (2: обрыв сети и пустой 500); итого
  vitest 51 (+10). Браузерная проверка Edge (`%TEMP%\pw_igps\network.mjs`) — 5/5
  (обрыв сети, пустой 500, HTML-502 без сырого HTML, обычный 401 не сломан).

## 17.12.2026 — меню «Личный состав»: подпункты вместо переключателя

- `Page.group` («группа меню») в `apps.accounts`: поле модели + миграция `0003`,
  `PageDef.group`, `sync_rbac`, `/api/auth/me` → `pages[].group`, админка.
  Устаревшая страница `personnel` удалена; `sync_rbac` создал три страницы с
  `group="Личный состав"`: `personnel-cadets` (`/personnel/cadets`),
  `personnel-employees`, `personnel-workers` (право `personnel.view` — у всех).
- Фронт: `menuSections` (`entities/session`) собирает страницы с общим `group`
  в группу; `AppNavbar` рендерит `NavGroup` (Mantine `NavLink` с `opened`/`onChange`,
  раскрыта на активной странице, ручное состояние запоминается; иконка — от первой
  страницы группы, через `createElement`). Страница «Личный состав» — три компонента
  (`PersonnelCadetsPage`/`Employees`/`Workers`) без `SegmentedControl`, заголовок =
  категория; prefetch в `pagesRegistry` на каждую (справочники + первая страница).
- В `Rank` (правка пользователя, попала в коммит `174fba4`) — подписи «вн. сл.»,
  добавлены «старшина вн. сл.», «генерал-лейтенант вн. сл.», «генерал-полковник
  вн. сл.»; догнана миграция `personnel.0002`, тесты обновлены под новые подписи.
- Тесты: pytest 124 (+2: группа в справочнике страниц и в `/api/auth/me`),
  vitest 53 (+2 `menuSections`); браузерная проверка Edge (`menu.mjs`) — 16/16
  (группа и подпункты, сворачивание, переходы, нет переключателя, фильтр, мобильный).



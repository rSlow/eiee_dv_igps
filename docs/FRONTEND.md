# Фронтенд — краткий справочник

Выжимка для быстрого старта в новом чате: структура, потоки и грабли библиотек
(Mantine 9, TanStack Table 9, openapi-fetch/react-query, vitest). Полные решения —
`docs/architecture.md` §3/§8, статус — `docs/HANDOFF.md`.

## Стек и команды

React 19.2, Vite 8, TypeScript 6, react-router 7 (`react-router-dom`),
@tanstack/react-query 5 + openapi-fetch + openapi-react-query, zustand 5 (+persist),
react-hook-form 7 + zod 4 (+@hookform/resolvers), Mantine 9 (`core/hooks/dates/
notifications/modals`), @tanstack/react-table 9, @dnd-kit, dayjs, @tabler/icons-react.
PostCSS-пресет Mantine (`postcss.config.cjs`); SCSS (sass-embedded) с автоимпортом
`src/styles/variables.scss` во все .scss. Тесты — vitest 5 + React Testing Library + jsdom.

```
npm run dev        # vite, /api проксирует на http://127.0.0.1:8000
npm run build      # tsc -b && vite build
npm run test       # vitest run (npm run test:watch — режим наблюдения)
npm run lint       # eslint .
npm run gen:api    # openapi-typescript docs/api/openapi.json → src/shared/types/api.d.ts
```

> ⚠️ В терминале агента лимит 30 с на вызов, а `npm test && npm run lint` (и с `build`)
> дольше — запускать **в фоне с логом** и читать файл, либо отдельными вызовами:
> `cd frontend && cmd /c "start /b npm test > %TEMP%\fe.log 2>&1"` → подождать → `type %TEMP%\fe.log`.

## Структура (FSD) и алиасы

Алиасы в `vite.config.ts` + `tsconfig.app.json`/`tsconfig.json`: `@` → `src`,
`@app`, `@pages`, `@widgets`, `@features`, `@entities`, `@shared`.
Направление импортов: `app → pages → widgets → features → entities → shared`.

```
src/
  main.tsx                     стили Mantine → index.css → <App/>
  app/App.tsx                  AppProviders + AppRouter
  app/providers/               AppProviders (QueryClient, MantineProvider, DatesProvider ru,
                               ModalsProvider, Notifications), theme.ts, colorScheme.ts
                               (менеджер цветовой схемы → localStorage), queryClient.ts
  app/router/                  pagesRegistry.tsx, AppRoutes.tsx (useRoutes), RequireAuth.tsx, AppRouter.tsx
  widgets/app-layout/          AppLayout (AppShell) + AppNavbar (меню из me.pages, группы по Page.group) + UserMenu
  pages/                       login, profile, forbidden, not-found, personnel (три страницы:
                               курсанты/сотрудники/работники), stroevki/journal/tests/testing (заглушки)
  features/login/              LoginForm (RHF+zod), schema.ts, useLogin
  features/logout/             useLogout, LogoutButton
  features/color-scheme/       ColorSchemeToggle — светлая/тёмная тема в шапке
  features/accessibility/      A11ySync, AccessibilityToggle, a11yStore — версия для слабовидящих
  entities/session/            useMe (api/me.ts), hasPermission/hasPage/sortedPages/menuSections/firstPagePath/formatRoles
  entities/personnel/          api/personnel.ts — useCadets/useEmployees/useWorkers/usePersonnelOptions
                               + queryOptions (cadets/employees/workers) для prefetch;
                               типы Cadet/Employee/Worker/PersonnelOptions
  shared/api/                  client.ts (apiClient, $api), tokens.ts, refresh.ts,
                               authMiddleware.ts, errorMiddleware.ts, errors.ts, index.ts
  shared/lib/                  ordering.ts (SortingState ↔ строка ordering API), icons.tsx (Page.icon → Tabler)
  shared/ui/                   DataTable/ (DataTable + dataTableFeatures + tests), FullScreenLoader, PagePlaceholder
  styles/a11y.css              версия для слабовидящих: масштаб шрифта и контрастные схемы
  test/setup.ts                jest-dom, cleanup, полифиллы matchMedia/ResizeObserver
```

## Сессия и авторизация

- Токены: `shared/api/tokens.ts` — zustand-store с `persist` в localStorage
  (ключ `eiee.auth.tokens`, поля `accessToken`/`refreshToken`). Хелперы вне React —
  `getAccessToken()`, `getRefreshToken()`, `setTokens(pair)`, `clearTokens()`;
  для компонентов — `useIsAuthenticated()`.
- `authMiddleware` (зарегистрирован через `apiClient.use(...)`):
  - `onRequest` — сохраняет `request.clone()` по `id` запроса (в POST-телом клон нужен
    для повтора), добавляет `Authorization: Bearer <access>` (кроме `/api/auth/login|refresh`);
  - `onResponse` — при 401 (кроме login/refresh) один раз вызывает `refreshSession()`
    и повторяет исходный запрос с новым токеном через `fetch(clone)`.
- `refreshSession()` (`shared/api/refresh.ts`) — single-flight (один запрос на все
  параллельные 401), идёт «сырым» fetch (не через клиент — иначе рекурсия), при ошибке/401
  вызывает `clearTokens()`.
- `entities/session/api/me.ts` — `useMe()`: `$api.useQuery('get', '/api/auth/me', {}, {enabled:
  isAuthenticated, retry: false})`; `ME_QUERY_KEY = ['get', '/api/auth/me']` для инвалидации.
- `features/login/useLogin.ts` — `$api.useMutation('post', '/api/auth/login')`; в `mutate`-колбэке
  `setTokens(pair)` + `invalidateQueries(ME_QUERY_KEY)`. Тело запроса — `{login, password}`,
  `login` — e-mail или телефон (логин для входа не используется); `loginSchema` обрезает
  пробелы, поле формы подписано «E-mail или телефон».
- `features/logout/useLogout.ts` — **не** через `mutate`: сначала `clearTokens()` +
  `queryClient.clear()`, затем best-effort `apiClient.POST('/api/auth/logout', {body: {refresh},
  headers: {Authorization: ...}})` (токен уже очищен, поэтому заголовок явный). Причина
  описана в «Грабли react-query».
- Ошибки API: `shared/api/errors.ts` — `isApiErrorBody`, `getErrorMessage(error, fallback)`,
  `getValidationIssues`, `getErrorCode`. openapi-react-query **бросает тело ошибки**
  (`{code, message, details}`), а не Error. Плюс константы синтезированных ошибок
  связи: `NETWORK_ERROR_CODE`/`NETWORK_ERROR_MESSAGE` (нет сети, `503`),
  `SERVER_UNAVAILABLE_CODE`/`SERVER_UNAVAILABLE_MESSAGE` (бэкенд не отвечает, `5xx`);
  `getErrorMessage` для `TypeError` (fetch reject) возвращает текст про связь.
- `errorMiddleware` (`shared/api/errorMiddleware.ts`, подключён в `client.ts`
  **до** `authMiddleware` — `onResponse`-обработчики вызываются в обратном порядке):
  - `onError` — fetch не выполнился (сеть/бэкенд лежит) → синтезирует `Response`
    `503 {code: "network_error", message: ...}`; `AbortError` (отмена запроса) не трогает;
  - `onResponse` — `normalizeErrorResponse`: ответ >= 400 не в нашем формате
    (пустое тело, HTML прокси) → JSON: 5xx → `server_unavailable`, прочие →
    `http_error` со статусом в тексте; валидные `{code, message, details}` и
    успешные ответы возвращаются как есть.
  - Зачем: при упавшем бэкенде прокси Vite отвечает 500 с пустым телом →
    openapi-fetch отдаёт `{error: undefined}`, react-query считает запрос успешным
    (`data: undefined`) — форма входа молчала; HTML-502 от nginx попадал в алерт.

## Роутинг и реестр страниц

- Бэкенд отдаёт `me.pages` (`code, title, path, icon, order`) — это и есть меню/маршруты.
  `app/router/pagesRegistry.tsx` сопоставляет `page.code` → модуль страницы:
  `{path, load: () => import('@pages/x').then((m) => m.XPage), prefetch?, permissions?}`
  (коды — `Pages.*` из `apps/accounts/pages.py`). `lazy`/`Suspense` не используем.
- `app/router/pageLoader.ts` — кеш компонентов (`getLoadedPage`, `loadPageComponent`),
  `preparePage` (чанк + опциональный `prefetch(queryClient)` для предзагрузки данных страницы),
  `usePageReady(code)` — готова ли страница текущего адреса.
- `AppRoutes.tsx`: маршруты строятся в `useMemo` из `sortedPages(me)` (есть в `me.pages` и в
  реестре) → `useRoutes(routeObjects)`. **Стартовый лоадер**: пока `isAuthenticated` и
  (`me` грузится ИЛИ первая страница не готова: `!booted && !pageReady`) — `FullScreenLoader`
  на весь экран; каркас показываем сразу с готовой страницей (без «прыжка» спиннера).
  `booted` — защёлка после первого показа каркаса: при переходах внутри приложения каркас
  уже не снимается (если чанк новой страницы не загружен — `PageOutlet` покажет
  `FullScreenLoader variant="content"`). `findRouteCode(me, pathname)` — какой код грузить
  (`/` → первая доступная страница).
- `/login` — публичная; всё остальное под `<RequireAuth/>` (без токена → `/login?next=...`)
  → `<AppLayout/>` (AppShell + `<Outlet/>`):
  `index` → `HomeRedirect` (первая доступная страница, иначе заглушка «Нет доступных разделов»),
  страницы из `me.pages`, `*` → `FallbackRoute`: путь есть в реестре (но закрыт) → 403, иначе 404.
- `PageOutlet` (`code`): проверяет `permissions` из реестра через `hasPermission` → 403,
  затем рендерит компонент из кеша (`createElement(Page)` — компонент не создаётся в рендере,
  иначе ругается `react-hooks/static-components`); не загружен — запускает загрузку и показывает
  content-лоадер.
- **Как добавить страницу**: константа + `PageDef` в `backend/apps/accounts/pages.py`
  (`PageDef.group` — необязательная раскрывающаяся группа меню, например «Личный состав») →
  `sync_rbac` (и выдать страницу роли в админке; устаревшие записи из БД не удаляются —
  лишние страницы убирать в админке/шеллом) → модуль `src/pages/<name>/index.ts`
  с компонентом → запись в `pagesRegistry` (`path`, `load`, при необходимости `prefetch`
  и `permissions`).

## Меню и страницы «Личный состав»

- Меню (`widgets/app-layout/ui/AppNavbar`): `menuSections(sortedPages(me))`
  (`entities/session/model/access.ts`) собирает страницы с одинаковым `Page.group`
  в группу (`{type: 'group', title, pages}`), остальные остаются отдельными пунктами
  (`{type: 'page', page}`). Группа — Mantine `NavLink` с детьми (`opened`/`onChange`,
  `childrenOffset`): раскрыта, пока в ней находится активная страница, ручное
  сворачивание запоминается; иконка — от первой страницы группы (через `createElement`,
  иначе ругается `react-hooks/static-components`). ⚠️ Родительский `NavLink` с детьми
  рендерится как `<a>` без `href` с `aria-expanded` (в Playwright это не `role=button`
  и не `role=link`); на мобильном `AppShell` прячет навбар сдвигом за экран
  (`transform`), а не `display: none`.
- `entities/personnel` — типы из схемы (`Cadet`, `Employee`, `Worker`, `Group`,
  `PersonnelOptions`), хуки `$api.useQuery` с `placeholderData: keepPreviousData`
  (таблица не мигает при смене страницы/фильтра), `personnelOptionsQueryOptions()` и
  `cadetsQueryOptions`/`employeesQueryOptions`/`workersQueryOptions` — для `prefetch`.
- `pages/personnel`:
  - `model/filters.ts` — `PersonnelCategory`, `PersonnelFilters` (значения Select
    хранятся строками), `EMPTY_FILTERS`, `buildListParams` (пустые фильтры не
    отправляются, `group`/`course` → числа), `groupsForCourse` (группы выбранного курса),
    `hasActiveFilters`; тесты `model/filters.test.ts`;
  - `ui/columns.tsx` — колонки трёх категорий: id колонки = поле `ordering` API
    (`rank`, `group__course`, `group__name`); несортируемые — `enableSorting: false`;
    даты — dayjs `DD.MM.YYYY`, пустые значения — «—»;
  - `ui/FiltersBar.tsx` — поиск по ФИО, звание (курсанты/сотрудники), пол, курс и
    группа (курсанты; при смене курса группа сбрасывается), кнопка сброса;
  - `ui/PersonnelPage.tsx` — общий `PersonnelPage({category})` (заголовок = категория,
    переключателя на странице нет: категория задаётся маршрутом) и три экспортируемых
    страницы `PersonnelCadetsPage` / `PersonnelEmployeesPage` / `PersonnelWorkersPage`;
    по категории — `CadetsTable` / `EmployeesTable` / `WorkersTable` (свой хук и
    `DataTable`). При смене фильтра/сортировки страница сбрасывается на 1; поиск —
    `useDebouncedValue` из `@mantine/hooks` (300 мс), при очистке поля запрос без поиска
    уходит сразу.
- Запросы: `$api.useQuery('get', '/api/personnel/cadets', {params: {query: params}}, ...)`.
- В `pagesRegistry` — три записи (`personnel-cadets`, `personnel-employees`,
  `personnel-workers`): путь `/personnel/<категория>`, `load` нужного компонента,
  `prefetch` (справочники фильтров + первая страница списка, `page=1, page_size=50` —
  ключ совпадает с начальным запросом страницы) и `permissions: ['personnel.view']`.
- Браузерная проверка — `%TEMP%\pw_igps\menu.mjs` (группа и подпункты меню,
  сворачивание, переходы, отсутствие переключателя, фильтр, мобильный drawer;
  16 проверок).

## Тема и версия для слабовидящих

- Цветовая схема — штатный менеджер Mantine `localStorageColorSchemeManager` с ключом
  `eiee.color-scheme` (`app/providers/colorScheme.ts`), `defaultColorScheme="auto"` (по
  умолчанию — как в системе). В `index.html` есть inline-скрипт, читающий тот же ключ и
  выставляющий `data-mantine-color-scheme` до загрузки бандла (без вспышки светлой темы).
  Переключатель — `features/color-scheme/ColorSchemeToggle` (ActionIcon в шапке,
  `aria-label` меняется: «Включить тёмную/светлую тему»).
- Версия для слабовидящих — `features/accessibility`:
  - `a11yStore` (zustand persist, ключ `eiee.a11y`): `enabled`, `fontSize`
    (`normal|large|xlarge`), `contrast` (`bw` — чёрным по белому, `wb` — белым по чёрному);
  - `A11ySync` (рендерится в `AppProviders`) в `useLayoutEffect` переносит настройки на
    `<html>` атрибутами `data-a11y="on"`, `data-a11y-font`, `data-a11y-contrast`;
  - `styles/a11y.css` (импорт в `main.tsx` после `index.css`): масштаб шрифта через
    `font-size` у `<html>` (112.5% / 125% — размеры Mantine в rem, растёт всё
    пропорционально) и переопределение корневых переменных Mantine (`--mantine-color-*`,
    палитр `gray-*`/`dark-*`, `--mantine-primary-color-*`): наш селектор
    `html[data-a11y='on'][data-a11y-contrast='...']` специфичнее `:root[data-mantine-color-scheme]`;
  - контраст задаёт цветовую схему Mantine: `AppProviders` передаёт `forceColorScheme`
    (bw → `light`, wb → `dark`); пока режим включён, переключатель темы в шапке скрыт
    (`AppLayout`) — при `forceColorScheme` `setColorScheme` становится no-op;
  - панель настроек — `AccessibilityToggle`: `Popover` в шапке (как и `Menu`, обязателен
    `hideDetached={false}`), внутри `Switch` + два `SegmentedControl`.
- Проверено в Edge (playwright-core, мобильная эмуляция 390×844): оба переключателя,
  сохранение после перезагрузки, отсутствие горизонтальной прокрутки.

## Грабли и особенности библиотек

### Mantine 9

- Стили подключаются **один раз** в `main.tsx` до `index.css`: `@mantine/core/styles.css`,
  `@mantine/dates/styles.css`, `@mantine/notifications/styles.css` (у modals своего css нет).
  `ColorSchemeScript`/`mantineHtmlProps` нужны для SSR/Next — в Vite SPA достаточно
  `data-mantine-color-scheme` на `<html>` (сейчас зашито `light` в `index.html`).
- `MantineProvider`: `theme` (из `createTheme`), `defaultColorScheme`, `forceColorScheme`,
  `env="test"` (в тестах отключает переходы/порталы). В `AppProviders` уже включены
  `DatesProvider` (locale ru, пн первый), `ModalsProvider`, `<Notifications/>`.
- `AppShell`: `header={{height: 56}}`, `navbar={{width, breakpoint, collapsed: {mobile: !opened}}}`,
  слоты `AppShell.Header/Navbar/Main`; `Burger` + `useDisclosure()` для мобильного меню.
- Полиморфный `component`: у `NavLink`/`Menu.Item`/`Button` работает
  `component={Link} to="..."`; у `Title` `to` не типизируется (используем `<Title><Link/></Title>`).
- ⚠️ `Menu`/`Popover` в шапке `AppShell` на мобильных — обязателен `hideDetached={false}`.
  Иначе после закрытия и повторного открытия Floating UI `hide()` возвращает
  `referenceHidden: true` (кнопка в `AppShell.Header` с `transform`) и Mantine вешает на
  дропдаун `display: none`: меню в DOM есть (`aria-expanded="true"`), но не отображается.
  Воспроизводится тачем (Playwright + Edge в мобильной эмуляции), в jsdom не ловится.
- Тема: `createTheme({primaryColor, defaultRadius, fontFamily, headings})`.
- CSS-переменные Mantine доступны как `var(--mantine-color-...)`; PostCSS-пресет даёт
  `rem()`, `light-dark()` и брейкпоинты (`mantine-breakpoint-*`) в CSS-модулях.

### TanStack Table 9 (не v8!)

- API полностью другой: сначала `features = tableFeatures({rowPaginationFeature,
  rowSortingFeature})` (module-level константа!), затем `useTable({features, columns, data, ...})`.
  Клиентские row-модели не подключаем — у нас серверные `manualPagination: true`,
  `manualSorting: true`, `rowCount: total`, `state: {pagination, sorting}` и
  `onPaginationChange`/`onSortingChange` (в обработчиках — `functionalUpdate(updater, current)`).
- Колонки: `createColumnHelper<typeof features, TData>()`; у нас обёртка
  `createDataTableColumnHelper<TData>()` (см. `shared/ui/DataTable/dataTableFeatures.ts`).
- Рендер: `<table.FlexRender header={header}/>` / `<table.FlexRender cell={cell}/>`,
  строки — `table.getRowModel().rows`, ячейки — `row.getAllCells()` (не getVisibleCells).
- Сортировка колонки: `header.column.getCanSort()`, `getIsSorted()`,
  `getToggleSortingHandler()`; `enableSorting: false` отключает.
- `data` должен быть стабильной ссылкой: пустой массив — общий `EMPTY_ROWS`, пустая
  сортировка — общий `EMPTY_SORTING` (иначе пересчёт модели на каждый рендер).
- Связь с API: id колонки = имя поля API; `shared/lib/ordering.ts`:
  `sortingToOrdering(sorting)` → `"full_name,-created_at"`, `orderingToSorting(str)` — обратно.
- `DataTable` полностью контролируемая: `columns, data, total, page, pageSize, onPageChange,
  onPageSizeChange, sorting, onSortingChange, isLoading, error, emptyText, pageSizeOptions`.
  Ошибка показывается алертом, пусто — `emptyText`, внизу «Записей: N» + Select размера + Pagination.

### openapi-fetch / openapi-react-query / react-query

- Клиент: `createFetchClient<paths>({baseUrl})`; **middleware нельзя передать в options** —
  только `apiClient.use(mw)`. `id` запроса одинаков в `onRequest` и `onResponse`;
  возвращать из `onResponse` можно только `Response` (не `Request`).
- Ошибки: клиент не бросает на HTTP-ошибки — возвращает `{data} | {error}`; хук-обёртка
  `$api` (`openapi-react-query`) бросает `error` (тело `{code, message, details}`) как исключение.
  ⚠️ `error` может быть `undefined` (пустое тело ответа) — тогда ничего не бросается
  и запрос выглядит успешным; именно это лечит `errorMiddleware` (см. «Сессия и авторизация»).
- `$api.useQuery(method, path, init, options)` — `init` обязателен для параметров/тела;
  ключ запроса `[method, path, init]` (инвалидация по префиксу `['get', '/api/auth/me']`).
- `$api.useMutation(method, path)` — **options не передавать** (именно с объектом options
  TS выводит тип результата в `never`), колбэки — во втором аргументе `mutate`.
- ⚠️ **Per-call колбэки `mutate(vars, {onSuccess/onSettled})` вызываются только у observer'а
  с живыми подписчиками** (`MutationObserver.#notify` → `hasListeners()`). Если компонент
  размонтируется до ответа сервера (например, logout + navigate), колбэк не сработает.
  Для побочных эффектов выхода/сброса — обычные функции/`finally`, а не `useMutation`.
- `queryClient` (дефолты): `refetchOnWindowFocus: false`, `retry: false`, `staleTime: 30s`.

### Прочее

- react-router 7: используем декларативный `useRoutes(routes)` внутри `BrowserRouter`
  (маршруты зависят от `me.pages`); `Navigate`, `Outlet`, `useLocation`, `useSearchParams`.
- zustand: `create()(persist(...))`, `partialize` — в storage только токены; вне React —
  `useTokensStore.getState()`.
- dayjs: `import 'dayjs/locale/ru'; dayjs.locale('ru')` в `AppProviders` (+ `DatesProvider`).
- Иконки: `shared/lib/icons.tsx` — `getPageIcon(Page.icon)` (user/users/clipboard/book/list/check,
  неизвестное → `IconPoint`); новые иконки добавлять туда же.
- `FullScreenLoader`: `variant="viewport"` (высота `100dvh` — до отрисовки каркаса, в `AppRoutes`;
  держится до готовности первой страницы, см. «Роутинг») и `variant="content"` (внутри
  `AppShell.Main`: `minHeight: calc(100dvh - var(--app-shell-header-offset)
  - var(--app-shell-padding) * 2)`, иначе 100vh не учитывает шапку/отступы — лоадер уезжает
  вниз-вправо и появляется прокрутка). Внутри каркаса всегда `content`.

### Тесты (vitest + RTL)

- `src/test/setup.ts`: `@testing-library/jest-dom/vitest`, `cleanup()` после каждого теста,
  полифиллы `window.matchMedia` и `ResizeObserver` (нужны Mantine в jsdom).
- `vite.config.ts` → `test`: jsdom, `include: ['src/**/*.test.{ts,tsx}']`, `css: false`.
  Импорт `defineConfig` — из `vitest/config`.
- Интеграционный тест `src/app/App.test.tsx` (приложение с сессией, выход из системы):
  - fetch подменяется через `vi.stubGlobal` **до** динамического `import('./App')`
    (openapi-fetch запоминает `globalThis.fetch` при создании клиента), между тестами
    `vi.resetModules()`;
  - `vi.stubEnv('VITE_API_URL', 'http://localhost')` — иначе `new Request('/api/...')` в Node
    падает («Failed to parse URL»);
  - в фейковом fetch обрабатывать относительные URL вручную (`new URL(raw, 'http://localhost')`);
  - страницы подгружаются через `pageLoader` (каркас появляется только после готовности
    первой страницы) — ждать `findBy...` с запасом времени и поднимать таймаут теста
    (`it(..., 30000)`): первый импорт Mantine небыстрый; отдельный тест с «задержанным»
    `/api/auth/me` проверяет, что до готовности профиля каркаса (`navigation`) нет — только лоадер.
- Mantine-компоненты в юнит-тестах оборачивать в `<MantineProvider env="test">`.
- `pages/login/ui/LoginPage.test.tsx` — интеграционный тест индикации недоступного
  бэкенда (обрыв сети и пустой 500): рендерит `LoginPage` в `MemoryRouter` +
  `QueryClientProvider` + `MantineProvider`, fetch стабится до динамического импорта;
  поля ищем по placeholder (Mantine без `id` не связывает `<label for>`).

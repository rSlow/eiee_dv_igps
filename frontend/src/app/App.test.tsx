import {fireEvent, render, screen, waitFor} from '@testing-library/react';
import {afterEach, beforeEach, describe, expect, it, vi} from 'vitest';

const ME = {
    id: 1,
    username: 'ivanov',
    full_name: 'Иванов Иван Иванович',
    email: 'ivanov@example.com',
    phone: '+79991234567',
    is_superuser: false,
    roles: [{code: 'admin', name: 'Администратор'}],
    permissions: [],
    pages: [
        {
            code: 'profile',
            title: 'Профиль',
            path: '/profile',
            icon: 'user',
            order: 10,
            group: '',
        },
    ],
};

function jsonResponse(body: unknown, status = 200): Response {
    return new Response(JSON.stringify(body), {
        status,
        headers: {'Content-Type': 'application/json'},
    });
}

describe('App: выход из системы', () => {
    let fetchCalls: string[] = [];

    beforeEach(() => {
        vi.resetModules();
        window.localStorage.clear();
        window.history.pushState({}, '', '/profile');

        // Node не умеет new Request() с относительным URL — даём клиенту абсолютный baseUrl
        vi.stubEnv('VITE_API_URL', 'http://localhost');
        fetchCalls = [];

        // fetch подменяется до импорта приложения: openapi-fetch запоминает
        // globalThis.fetch в момент создания клиента
        vi.stubGlobal(
            'fetch',
            vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
                const rawUrl =
                    typeof input === 'string'
                        ? input
                        : input instanceof URL
                          ? input.toString()
                          : input.url;
                const path = new URL(rawUrl, 'http://localhost').pathname;
                const method = (
                    init?.method ?? (input instanceof Request ? input.method : 'GET')
                ).toUpperCase();
                fetchCalls.push(`${method} ${path}`);

                if (method === 'GET' && path === '/api/auth/me') {
                    return jsonResponse(ME);
                }
                if (method === 'POST' && path === '/api/auth/logout') {
                    return jsonResponse({ok: true});
                }
                return jsonResponse({code: 'not_found', message: 'not found'}, 404);
            }),
        );
    });

    afterEach(() => {
        vi.unstubAllEnvs();
        vi.unstubAllGlobals();
    });

    /** Отрисовывает приложение с активной сессией и дожидается профиля. */
    async function renderAuthorizedApp() {
        const {App} = await import('./App');
        const {useTokensStore} = await import('@shared/api');

        useTokensStore.getState().setTokens({access: 'a.b.c', refresh: 'r.r.r'});
        render(<App/>);
        // ждём именно страницу профиля: кнопка «Выйти» есть только на ней
        await screen.findByRole('button', {name: 'Выйти'}, {timeout: 5000});
        return useTokensStore;
    }

    it('кнопка «Выйти» на странице профиля завершает сессию', async () => {
        const tokensStore = await renderAuthorizedApp();

        fireEvent.click(await screen.findByRole('button', {name: 'Выйти'}, {timeout: 5000}));

        await waitFor(() => {
            expect(tokensStore.getState().accessToken).toBeNull();
            expect(tokensStore.getState().refreshToken).toBeNull();
        });
        expect(await screen.findByText('Вход в систему', {}, {timeout: 3000})).toBeInTheDocument();
        // запрос на blacklist refresh ушёл на сервер
        expect(fetchCalls).toContain('POST /api/auth/logout');
    }, 30000);

    it('пункт «Выйти» в меню пользователя завершает сессию', async () => {
        const tokensStore = await renderAuthorizedApp();

        fireEvent.click(screen.getByRole('button', {name: 'Меню пользователя'}));
        fireEvent.click(await screen.findByRole('menuitem', {name: 'Выйти'}, {timeout: 5000}));

        await waitFor(() => {
            expect(tokensStore.getState().accessToken).toBeNull();
        });
        expect(await screen.findByText('Вход в систему', {}, {timeout: 3000})).toBeInTheDocument();
    }, 30000);

    it('до готовности профиля показывает полноэкранный лоадер без каркаса', async () => {
        let releaseMe: () => void = () => undefined;
        const meGate = new Promise<void>((resolve) => {
            releaseMe = resolve;
        });
        const baseFetch = globalThis.fetch;
        vi.stubGlobal(
            'fetch',
            vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
                const rawUrl =
                    typeof input === 'string'
                        ? input
                        : input instanceof URL
                          ? input.toString()
                          : input.url;
                if (new URL(rawUrl, 'http://localhost').pathname === '/api/auth/me') {
                    await meGate;
                }
                return baseFetch(input, init);
            }),
        );

        const {App} = await import('./App');
        const {useTokensStore} = await import('@shared/api');
        useTokensStore.getState().setTokens({access: 'a.b.c', refresh: 'r.r.r'});
        render(<App/>);

        // пока профиль не пришёл — только полноэкранный лоадер, каркаса нет
        expect(await screen.findByText('Загрузка…', {}, {timeout: 3000})).toBeInTheDocument();
        expect(screen.queryByRole('navigation')).not.toBeInTheDocument();
        expect(screen.queryByText('Загрузка профиля…')).not.toBeInTheDocument();

        releaseMe();

        // каркас и готовая страница появляются вместе
        expect(await screen.findByRole('navigation', {}, {timeout: 5000})).toBeInTheDocument();
        expect(
            await screen.findByRole('button', {name: 'Выйти'}, {timeout: 5000}),
        ).toBeInTheDocument();
        expect(screen.queryByText('Загрузка…')).not.toBeInTheDocument();
    }, 30000);
});

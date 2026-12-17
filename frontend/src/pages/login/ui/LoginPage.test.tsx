import {MantineProvider} from '@mantine/core';
import {QueryClient, QueryClientProvider} from '@tanstack/react-query';
import {fireEvent, render, screen} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';
import {afterEach, beforeEach, describe, expect, it, vi} from 'vitest';

import {NETWORK_ERROR_MESSAGE, SERVER_UNAVAILABLE_MESSAGE} from '@shared/api/errors';

/**
 * Интеграционный тест страницы входа: когда бэкенд недоступен, пользователь
 * должен видеть понятную ошибку, а не тишину (раньше пустой 500 от прокси Vite
 * превращался в «успешный» вход с data: undefined).
 */
describe('страница входа: бэкенд недоступен', () => {
    beforeEach(() => {
        vi.resetModules();
        window.localStorage.clear();
        // Node не умеет new Request() с относительным URL — даём клиенту абсолютный baseUrl
        vi.stubEnv('VITE_API_URL', 'http://localhost');
    });

    afterEach(() => {
        vi.unstubAllEnvs();
        vi.unstubAllGlobals();
    });

    /** Отрисовывает страницу входа и отправляет форму. */
    async function submitLogin() {
        // fetch подменяется до импорта: openapi-fetch запоминает globalThis.fetch
        // в момент создания клиента (см. src/app/App.test.tsx)
        const {LoginPage} = await import('./LoginPage');
        const queryClient = new QueryClient();
        render(
            <MantineProvider env="test">
                <QueryClientProvider client={queryClient}>
                    <MemoryRouter initialEntries={['/login']}>
                        <LoginPage/>
                    </MemoryRouter>
                </QueryClientProvider>
            </MantineProvider>,
        );

        fireEvent.change(
            screen.getByPlaceholderText('ivanov@example.ru или +7 999 123-45-67'),
            {target: {value: 'ivanov@example.com'}},
        );
        fireEvent.change(screen.getByPlaceholderText('Введите пароль'), {
            target: {value: 'secret-pass'},
        });
        fireEvent.click(screen.getByRole('button', {name: 'Войти'}));
    }

    it('обрыв сети: показывает «нет связи с сервером»', async () => {
        vi.stubGlobal(
            'fetch',
            vi.fn(async () => {
                throw new TypeError('Failed to fetch');
            }),
        );

        await submitLogin();

        expect(
            await screen.findByText(NETWORK_ERROR_MESSAGE, {}, {timeout: 5000}),
        ).toBeInTheDocument();
    }, 30000);

    it('500 с пустым телом (прокси без бэкенда): показывает «сервер недоступен»', async () => {
        vi.stubGlobal(
            'fetch',
            vi.fn(async () => new Response('', {status: 500})),
        );

        await submitLogin();

        expect(
            await screen.findByText(SERVER_UNAVAILABLE_MESSAGE, {}, {timeout: 5000}),
        ).toBeInTheDocument();
    }, 30000);
});

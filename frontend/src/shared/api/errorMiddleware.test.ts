import {describe, expect, it} from 'vitest';

import {
    NETWORK_ERROR_CODE,
    NETWORK_ERROR_MESSAGE,
    SERVER_UNAVAILABLE_CODE,
    SERVER_UNAVAILABLE_MESSAGE,
} from './errors';
import {errorToResponse, networkErrorResponse, normalizeErrorResponse} from './errorMiddleware';

describe('нормализация ошибок связи и ответов прокси', () => {
    it('ответ нашего API в формате {code, message, details} не меняется', async () => {
        const response = new Response(
            JSON.stringify({code: 'invalid_credentials', message: 'Неверный пароль', details: null}),
            {status: 401, headers: {'Content-Type': 'application/json'}},
        );

        const result = await normalizeErrorResponse(response);

        expect(result).toBe(response);
    });

    it('успешный ответ не трогаем', async () => {
        const response = new Response('{"ok":true}', {status: 200});

        expect(await normalizeErrorResponse(response)).toBe(response);
    });

    it('500 с пустым телом (прокси Vite при упавшем бэкенде) → JSON «сервер недоступен»', async () => {
        const result = await normalizeErrorResponse(new Response('', {status: 500}));

        expect(result.status).toBe(500);
        await expect(result.json()).resolves.toEqual({
            code: SERVER_UNAVAILABLE_CODE,
            message: SERVER_UNAVAILABLE_MESSAGE,
            details: null,
        });
    });

    it('502 с HTML-страницей nginx → JSON без HTML', async () => {
        const response = new Response('<html><body>502 Bad Gateway</body></html>', {
            status: 502,
            headers: {'Content-Type': 'text/html'},
        });

        const result = await normalizeErrorResponse(response);

        expect(result.status).toBe(502);
        await expect(result.json()).resolves.toEqual({
            code: SERVER_UNAVAILABLE_CODE,
            message: SERVER_UNAVAILABLE_MESSAGE,
            details: null,
        });
    });

    it('4xx не в нашем формате → единый формат http_error со статусом в тексте', async () => {
        const result = await normalizeErrorResponse(
            new Response('<html>not found</html>', {status: 404}),
        );

        expect(result.status).toBe(404);
        const body = await result.json();
        expect(body.code).toBe('http_error');
        expect(body.message).toContain('404');
    });

    it('обрыв сети → ответ 503 network_error', async () => {
        const result = networkErrorResponse();

        expect(result.status).toBe(503);
        await expect(result.json()).resolves.toEqual({
            code: NETWORK_ERROR_CODE,
            message: NETWORK_ERROR_MESSAGE,
            details: null,
        });
    });

    it('fetch упал с TypeError → ответ network_error; отмена запроса — не ошибка', () => {
        const failed = errorToResponse(new TypeError('Failed to fetch'));
        expect(failed).toBeInstanceOf(Response);
        expect(failed?.status).toBe(503);

        expect(errorToResponse(new DOMException('aborted', 'AbortError'))).toBeUndefined();
    });
});

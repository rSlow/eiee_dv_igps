import type {Middleware} from 'openapi-fetch';

import {
    isApiErrorBody,
    NETWORK_ERROR_CODE,
    NETWORK_ERROR_MESSAGE,
    SERVER_UNAVAILABLE_CODE,
    SERVER_UNAVAILABLE_MESSAGE,
} from './errors';

/**
 * Ошибки связи и «не наших» ответов → единый формат `{code, message, details}`.
 *
 * Наш API на любой статус >= 400 отдаёт `{code, message, details}` (`apps.core.errors`).
 * Но ошибку может вернуть и не он:
 * - обрыв сети / бэкенд не запущен — fetch вообще падает (TypeError «Failed to fetch»);
 * - прокси Vite при упавшем бэкенде отвечает 500 с пустым телом — openapi-fetch тогда
 *   возвращает `{error: undefined}`, openapi-react-query не бросает ошибку и запрос
 *   выглядит успешным с `data: undefined` (форма входа молчала);
 * - nginx при недоступном бэкенде отдаёт 502 с HTML-страницей — в алерт попадал HTML.
 *
 * Middleware превращает такие случаи в ответ с JSON-телом нашего формата, чтобы
 * `openapi-react-query` бросил ошибку, а `getErrorMessage` показал понятный текст.
 */

/** Ответ в едином формате ошибок API (см. `apps/core/errors.py`). */
function errorResponse(status: number, code: string, message: string): Response {
    return new Response(JSON.stringify({code, message, details: null}), {
        status,
        headers: {'Content-Type': 'application/json'},
    });
}

/** Ответ «сервер не ответил» для сетевых сбоев (`fetch` не выполнился). */
export function networkErrorResponse(): Response {
    return errorResponse(503, NETWORK_ERROR_CODE, NETWORK_ERROR_MESSAGE);
}

/**
 * Приводит ответ с ошибкой к нашему формату.
 *
 * Ответы, которые уже в формате `{code, message, details}` (и все успешные),
 * возвращаются как есть. Остальные (пустое тело, HTML прокси) заменяются на JSON:
 * 5xx → «сервер недоступен», прочие → `http_error` с кодом статуса в тексте.
 */
export async function normalizeErrorResponse(response: Response): Promise<Response> {
    if (response.status < 400) {
        return response;
    }

    // читаем клон, чтобы не «съесть» тело исходного ответа
    const text = await response.clone().text();
    if (text) {
        try {
            if (isApiErrorBody(JSON.parse(text))) {
                return response;
            }
        } catch {
            // тело не JSON (например, HTML-страница ошибки прокси) — нормализуем ниже
        }
    }

    if (response.status >= 500) {
        return errorResponse(response.status, SERVER_UNAVAILABLE_CODE, SERVER_UNAVAILABLE_MESSAGE);
    }
    return errorResponse(
        response.status,
        'http_error',
        `Не удалось выполнить запрос (HTTP ${response.status})`,
    );
}

/**
 * Исключение fetch → ответ с ошибкой.
 * Отмена запроса (AbortError, например при уходе со страницы) ошибкой не считается.
 */
export function errorToResponse(error: unknown): Response | undefined {
    if (error instanceof DOMException && error.name === 'AbortError') {
        return undefined;
    }
    return networkErrorResponse();
}

/** Middleware api-клиента: нормализует сетевые сбои и ответы прокси. */
export const errorMiddleware: Middleware = {
    onResponse({response}) {
        return normalizeErrorResponse(response);
    },
    onError({error}) {
        return errorToResponse(error);
    },
};

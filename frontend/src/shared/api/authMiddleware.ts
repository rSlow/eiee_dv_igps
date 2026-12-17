import type {Middleware} from 'openapi-fetch';

import {refreshSession} from './refresh';
import {getAccessToken} from './tokens';

/** Ручки, которым Bearer-токен не нужен (и повтор после refresh не делаем). */
const OPEN_ROUTES = new Set(['/api/auth/login', '/api/auth/refresh']);

/**
 * Клоны запросов, снятые до отправки (по id запроса).
 * Нужны, чтобы повторить запрос после успешного обновления токена:
 * исходный Request к этому моменту уже прочитан fetch-ем.
 */
const requestClones = new Map<string, Request>();

/**
 * Middleware api-клиента: подставляет `Authorization: Bearer <access>`
 * и один раз повторяет запрос после обновления токена при ответе 401.
 */
export const authMiddleware: Middleware = {
    onRequest({request, id, schemaPath}) {
        try {
            requestClones.set(id, request.clone());
        } catch {
            // тело запроса уже прочитано — повтор после refresh будет недоступен
        }

        if (OPEN_ROUTES.has(schemaPath)) {
            return request;
        }

        const token = getAccessToken();
        if (token !== null) {
            request.headers.set('Authorization', `Bearer ${token}`);
        }
        return request;
    },

    async onResponse({response, id, schemaPath}) {
        const clone = requestClones.get(id);
        requestClones.delete(id);

        if (response.status !== 401 || OPEN_ROUTES.has(schemaPath) || clone === undefined) {
            return response;
        }

        const pair = await refreshSession();
        if (pair === null) {
            return response;
        }

        clone.headers.set('Authorization', `Bearer ${pair.access}`);
        try {
            return await fetch(clone);
        } catch {
            return response;
        }
    },
};

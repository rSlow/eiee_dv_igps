import createFetchClient from 'openapi-fetch';
import createQueryClient from 'openapi-react-query';

import type { paths } from '@shared/types/api';

/**
 * Базовый адрес API.
 *
 * По умолчанию пустой — запросы идут на тот же origin по путям из OpenAPI-схемы
 * (например, /api/content/articles/). В dev /api проксирует Vite (vite.config.ts),
 * в prod — nginx на хосте (location /api/ → http://127.0.0.1:8000).
 * SPA и API всегда на одном origin, поэтому CORS не нужен.
 * При необходимости адрес переопределяется переменной окружения VITE_API_URL.
 */
const baseUrl = import.meta.env.VITE_API_URL ?? '';

export const apiClient = createFetchClient<paths>({ baseUrl });

/**
 * Обёртка над @tanstack/react-query.
 * Пример: $api.useQuery('get', '/api/content/articles/', { params: { query: { page: 1 } } })
 */
export const $api = createQueryClient(apiClient);

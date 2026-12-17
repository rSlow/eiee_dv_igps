import {QueryClient} from '@tanstack/react-query';

/**
 * Общий QueryClient приложения.
 *
 * `retry: false` — ошибки нашего API приходят в едином формате ({code, message}),
 * повторять их бессмысленно; при необходимости повтор включаем точечно в запросе.
 */
export const queryClient = new QueryClient({
    defaultOptions: {
        queries: {
            refetchOnWindowFocus: false,
            retry: false,
            staleTime: 30_000,
        },
        mutations: {
            retry: false,
        },
    },
});

import {useQueryClient} from '@tanstack/react-query';

import {apiClient, clearTokens, getAccessToken, getRefreshToken} from '@shared/api';

/**
 * Выход из системы.
 *
 * Локальная сессия завершается мгновенно: токены чистятся, кеш запросов
 * сбрасывается — guard сам уводит на /login. Запрос `POST /api/auth/logout`
 * (refresh → blacklist) уходит вдогонку и нужен только серверу: ошибки сети
 * выходу не мешают.
 *
 * Почему не `useMutation` + `mutate(vars, {onSettled})`: per-call колбэки
 * react-query вызываются только у observer'а с живыми подписчиками
 * (`MutationObserver.#notify` → `hasListeners()`), а компонент после клика
 * сразу уходит с экрана, и колбэк не срабатывает.
 */
export function useLogout() {
    const queryClient = useQueryClient();

    const logout = () => {
        const access = getAccessToken();
        const refresh = getRefreshToken();

        clearTokens();
        queryClient.clear();

        if (refresh !== null) {
            // токены уже очищены локально, поэтому Authorization передаём явно
            void apiClient
                .POST('/api/auth/logout', {
                    body: {refresh},
                    headers: access !== null ? {Authorization: `Bearer ${access}`} : {},
                })
                .catch(() => undefined);
        }
    };

    return {logout};
}


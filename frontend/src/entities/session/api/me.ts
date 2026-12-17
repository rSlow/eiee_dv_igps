import {$api, useIsAuthenticated} from '@shared/api';
import type {components} from '@shared/types/api';

export type Me = components['schemas']['MeOut'];
export type MePage = components['schemas']['PageOut'];
export type MeRole = components['schemas']['RoleOut'];

/** Префикс ключа запроса профиля — для инвалидации после входа/выхода. */
export const ME_QUERY_KEY = ['get', '/api/auth/me'] as const;

/**
 * Профиль текущего пользователя: роли, права и доступные страницы.
 * Запрос уходит только при наличии токена сессии.
 */
export function useMe() {
    const isAuthenticated = useIsAuthenticated();
    return $api.useQuery('get', '/api/auth/me', {}, {
        enabled: isAuthenticated,
        retry: false,
        staleTime: 5 * 60 * 1000,
    });
}

import {useQueryClient} from '@tanstack/react-query';

import {$api, clearTokens, getRefreshToken} from '@shared/api';

/**
 * Выход из системы.
 *
 * Отправляет refresh в blacklist (`POST /api/auth/logout`), затем в любом случае
 * чистит токены и кеш запросов — даже если запрос не дошёл до сервера.
 */
export function useLogout() {
    const queryClient = useQueryClient();
    const mutation = $api.useMutation('post', '/api/auth/logout');

    const logout = () => {
        const finish = () => {
            clearTokens();
            queryClient.clear();
        };

        const refresh = getRefreshToken();
        if (refresh === null) {
            finish();
            return;
        }
        mutation.mutate({body: {refresh}}, {onSettled: finish});
    };

    return {logout, isPending: mutation.isPending};
}

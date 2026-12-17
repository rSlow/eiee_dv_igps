import {useQueryClient} from '@tanstack/react-query';

import {ME_QUERY_KEY} from '@entities/session';
import {$api, setTokens} from '@shared/api';

/**
 * Вход по e-mail или телефону и паролю (`POST /api/auth/login`).
 * При успехе сохраняет пару токенов и перезапрашивает профиль.
 */
export function useLogin() {
    const queryClient = useQueryClient();
    const mutation = $api.useMutation('post', '/api/auth/login');

    const login = (
        body: {login: string; password: string},
        options?: {onSuccess?: () => void},
    ) => {
        mutation.mutate(
            {body},
            {
                onSuccess(pair) {
                    setTokens(pair);
                    void queryClient.invalidateQueries({queryKey: ME_QUERY_KEY});
                    options?.onSuccess?.();
                },
            },
        );
    };

    return {login, isPending: mutation.isPending, error: mutation.error};
}

import {clearTokens, getRefreshToken, setTokens, type TokenPair} from './tokens';

const baseUrl = import.meta.env.VITE_API_URL ?? '';

/** Единственный выполняющийся запрос обновления: параллельные 401 ждут его результат. */
let refreshPromise: Promise<TokenPair | null> | null = null;

/**
 * Обновить пару токенов через `POST /api/auth/refresh`.
 *
 * Запрос идёт через «сырой» fetch, а не через apiClient — иначе ошибка refresh
 * снова попадала бы в middleware и зацикливала обновление.
 * Возвращает новую пару или null (сессия сброшена/сеть недоступна).
 */
export function refreshSession(): Promise<TokenPair | null> {
    if (refreshPromise === null) {
        refreshPromise = doRefresh().finally(() => {
            refreshPromise = null;
        });
    }
    return refreshPromise;
}

async function doRefresh(): Promise<TokenPair | null> {
    const refresh = getRefreshToken();
    if (refresh === null) {
        return null;
    }

    let response: Response;
    try {
        response = await fetch(`${baseUrl}/api/auth/refresh`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({refresh}),
        });
    } catch {
        // сеть недоступна — токены не трогаем, повторим при следующем запросе
        return null;
    }

    if (!response.ok) {
        // refresh истёк/отозван — сессия больше не действительна
        clearTokens();
        return null;
    }

    const pair = (await response.json()) as TokenPair;
    setTokens(pair);
    return pair;
}

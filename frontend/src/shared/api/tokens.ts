import {create} from 'zustand';
import {persist} from 'zustand/middleware';

/** Пара JWT, которую возвращают `POST /api/auth/login` и `POST /api/auth/refresh`. */
export interface TokenPair {
    access: string;
    refresh: string;
}

interface TokensState {
    accessToken: string | null;
    refreshToken: string | null;
    setTokens: (pair: TokenPair) => void;
    clearTokens: () => void;
}

/** Ключ localStorage, под которым лежит пара токенов. */
export const TOKENS_STORAGE_KEY = 'eiee.auth.tokens';

/**
 * Хранилище токенов сессии (zustand + persist в localStorage).
 *
 * MVP-решение: токены в localStorage переживают перезагрузку страницы.
 * Усиление (httpOnly-cookie) — отдельной задачей, см. docs/architecture.md §3.
 */
export const useTokensStore = create<TokensState>()(
    persist(
        (set) => ({
            accessToken: null,
            refreshToken: null,
            setTokens: (pair) => set({accessToken: pair.access, refreshToken: pair.refresh}),
            clearTokens: () => set({accessToken: null, refreshToken: null}),
        }),
        {
            name: TOKENS_STORAGE_KEY,
            partialize: (state) => ({
                accessToken: state.accessToken,
                refreshToken: state.refreshToken,
            }),
        },
    ),
);

/** Текущий access-токен (для кода вне React — middleware, утилиты). */
export const getAccessToken = (): string | null => useTokensStore.getState().accessToken;

/** Текущий refresh-токен. */
export const getRefreshToken = (): string | null => useTokensStore.getState().refreshToken;

/** Сохранить новую пару токенов. */
export const setTokens = (pair: TokenPair): void => useTokensStore.getState().setTokens(pair);

/** Сбросить сессию (выход, недействительный refresh). */
export const clearTokens = (): void => useTokensStore.getState().clearTokens();

/** Есть ли активная сессия — для React-компонентов. */
export const useIsAuthenticated = (): boolean =>
    useTokensStore((state) => state.accessToken !== null);

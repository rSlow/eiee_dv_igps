import {useQueryClient, type QueryClient} from '@tanstack/react-query';
import {useEffect, useState} from 'react';
import type {ComponentType} from 'react';

import {pagesRegistry} from './pagesRegistry';

/** Уже загруженные компоненты страниц (кэш модулей). */
const loadedPages = new Map<string, ComponentType>();
/** Страницы, у которых загружен чанк и выполнена предзагрузка данных. */
const preparedPages = new Set<string>();
/** Выполняющиеся загрузки чанков (дедупликация). */
const pendingPages = new Map<string, Promise<ComponentType | null>>();

/** Компонент страницы, если чанк уже загружен (иначе null). */
export function getLoadedPage(code: string): ComponentType | null {
    return loadedPages.get(code) ?? null;
}

/** Загружает (и кэширует) компонент страницы по коду; при ошибке вернёт null. */
export function loadPageComponent(code: string): Promise<ComponentType | null> {
    const entry = pagesRegistry[code];
    if (entry === undefined) {
        return Promise.resolve(null);
    }

    const cached = loadedPages.get(code);
    if (cached !== undefined) {
        return Promise.resolve(cached);
    }

    let pending = pendingPages.get(code);
    if (pending === undefined) {
        pending = entry
            .load()
            .then((component) => {
                loadedPages.set(code, component);
                return component;
            })
            .catch(() => null)
            .finally(() => {
                pendingPages.delete(code);
            });
        pendingPages.set(code, pending);
    }
    return pending;
}

/** Готовит страницу: чанк + предзагрузка данных (`prefetch` из реестра). */
async function preparePage(code: string, queryClient: QueryClient): Promise<void> {
    if (preparedPages.has(code)) {
        return;
    }
    const component = await loadPageComponent(code);
    if (component === null) {
        return;
    }
    const prefetch = pagesRegistry[code]?.prefetch;
    if (prefetch !== undefined) {
        try {
            await prefetch(queryClient);
        } catch {
            // ошибку покажет сама страница — лоадер из-за неё не держим
        }
    }
    preparedPages.add(code);
}

/**
 * Готовность страницы к показу: чанк загружен и данные предзагружены.
 *
 * Используется для стартового лоадера на весь экран: каркас (`AppShell`) показываем
 * только вместе с готовой страницей — спиннер не «прыгает» из центра экрана
 * в центр контента.
 */
export function usePageReady(code: string | null): boolean {
    const queryClient = useQueryClient();
    const [readyCode, setReadyCode] = useState<string | null>(() =>
        code !== null && preparedPages.has(code) ? code : null,
    );

    useEffect(() => {
        if (code === null || preparedPages.has(code)) {
            return;
        }
        let cancelled = false;
        void preparePage(code, queryClient).then(() => {
            if (!cancelled) {
                setReadyCode(code);
            }
        });
        return () => {
            cancelled = true;
        };
    }, [code, queryClient]);

    if (code === null) {
        return true;
    }
    return preparedPages.has(code) || readyCode === code;
}

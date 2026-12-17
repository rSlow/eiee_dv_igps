import type {QueryClient} from '@tanstack/react-query';
import type {ComponentType} from 'react';

export interface PageRegistryEntry {
    /** Путь по умолчанию (как в backend/apps/accounts/pages.py) — для ответа 403 на закрытые разделы. */
    path: string;
    /** Загрузчик страницы: динамический импорт даёт отдельный чанк. */
    load: () => Promise<ComponentType>;
    /**
     * Необязательная предзагрузка данных страницы (например,
     * `queryClient.ensureQueryData(...)`): стартовый лоадер держится, пока она не выполнится.
     */
    prefetch?: (queryClient: QueryClient) => Promise<unknown>;
    /** Доп. права: если у пользователя нет хотя бы одного — страница отдаёт 403. */
    permissions?: string[];
}

/**
 * Реестр страниц: `page.code` из `GET /api/auth/me` → модуль страницы.
 *
 * Коды — из реестра бэкенда (`backend/apps/accounts/pages.py`, класс `Pages`).
 * Меню и доступные маршруты строятся по `me.pages` (выдаются ролям в админке),
 * а этот реестр только сопоставляет код с компонентом.
 */
export const pagesRegistry: Record<string, PageRegistryEntry> = {
    profile: {
        path: '/profile',
        load: () => import('@pages/profile').then((module) => module.ProfilePage),
    },
    personnel: {
        path: '/personnel',
        load: () => import('@pages/personnel').then((module) => module.PersonnelPage),
    },
    stroevki: {
        path: '/stroevki',
        load: () => import('@pages/stroevki').then((module) => module.StroevkiPage),
    },
    journal: {
        path: '/journal',
        load: () => import('@pages/journal').then((module) => module.JournalPage),
    },
    tests: {
        path: '/tests',
        load: () => import('@pages/tests').then((module) => module.TestsPage),
    },
    testing: {
        path: '/testing',
        load: () => import('@pages/testing').then((module) => module.TestingPage),
    },
};

import {lazy, type ComponentType, type LazyExoticComponent} from 'react';

export interface PageRegistryEntry {
    /** Путь по умолчанию (как в backend/apps/accounts/pages.py) — для ответа 403 на закрытые разделы. */
    path: string;
    /** Ленивый компонент страницы (отдельный чанк). */
    component: LazyExoticComponent<ComponentType>;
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
        component: lazy(() => import('@pages/profile').then((module) => ({default: module.ProfilePage}))),
    },
    personnel: {
        path: '/personnel',
        component: lazy(() =>
            import('@pages/personnel').then((module) => ({default: module.PersonnelPage})),
        ),
    },
    stroevki: {
        path: '/stroevki',
        component: lazy(() =>
            import('@pages/stroevki').then((module) => ({default: module.StroevkiPage})),
        ),
    },
    journal: {
        path: '/journal',
        component: lazy(() => import('@pages/journal').then((module) => ({default: module.JournalPage}))),
    },
    tests: {
        path: '/tests',
        component: lazy(() => import('@pages/tests').then((module) => ({default: module.TestsPage}))),
    },
    testing: {
        path: '/testing',
        component: lazy(() => import('@pages/testing').then((module) => ({default: module.TestingPage}))),
    },
};

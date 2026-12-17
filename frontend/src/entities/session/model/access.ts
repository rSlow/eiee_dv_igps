import type {Me, MePage} from '../api/me';

/** Есть ли у пользователя право (код из `apps/accounts/permissions.py`). */
export function hasPermission(me: Me | null | undefined, permission: string): boolean {
    return me?.permissions.includes(permission) ?? false;
}

/** Доступна ли пользователю страница по коду (`page.code` из `/api/auth/me`). */
export function hasPage(me: Me | null | undefined, pageCode: string): boolean {
    return me?.pages.some((page) => page.code === pageCode) ?? false;
}

/** Страницы для меню — в порядке `order` из бэкенда. */
export function sortedPages(me: Me | null | undefined): MePage[] {
    if (!me) {
        return [];
    }
    return [...me.pages].sort((a, b) => a.order - b.order);
}

/** Первая доступная страница (куда вести после входа). */
export function firstPagePath(me: Me | null | undefined): string | null {
    return sortedPages(me)[0]?.path ?? null;
}

/** Роли одной строкой для профиля («Администратор, Преподаватель»). */
export function formatRoles(me: Me | null | undefined): string {
    if (!me || me.roles.length === 0) {
        return '—';
    }
    return me.roles.map((role) => role.name).join(', ');
}

import {describe, expect, it} from 'vitest';

import type {Me} from '../api/me';
import {firstPagePath, formatRoles, hasPage, hasPermission, sortedPages} from './access';

const me: Me = {
    id: 1,
    username: 'ivanov',
    full_name: 'Иванов Иван Иванович',
    email: '',
    is_superuser: false,
    roles: [{code: 'teacher', name: 'Преподаватель'}],
    permissions: ['stroevki.create'],
    pages: [
        {code: 'personnel', title: 'Личный состав', path: '/personnel', icon: 'users', order: 20},
        {code: 'profile', title: 'Профиль', path: '/profile', icon: 'user', order: 10},
    ],
};

describe('доступы пользователя по /api/auth/me', () => {
    it('проверяет наличие права', () => {
        expect(hasPermission(me, 'stroevki.create')).toBe(true);
        expect(hasPermission(me, 'tests.manage')).toBe(false);
        expect(hasPermission(null, 'stroevki.create')).toBe(false);
    });

    it('проверяет доступ к странице по коду', () => {
        expect(hasPage(me, 'profile')).toBe(true);
        expect(hasPage(me, 'tests')).toBe(false);
        expect(hasPage(undefined, 'profile')).toBe(false);
    });

    it('страницы меню отсортированы по order', () => {
        expect(sortedPages(me).map((page) => page.code)).toEqual(['profile', 'personnel']);
    });

    it('первая доступная страница — для редиректа с корня', () => {
        expect(firstPagePath(me)).toBe('/profile');
        expect(firstPagePath(null)).toBeNull();
    });

    it('роли выводятся одной строкой', () => {
        expect(formatRoles(me)).toBe('Преподаватель');
        expect(formatRoles({...me, roles: []})).toBe('—');
    });
});

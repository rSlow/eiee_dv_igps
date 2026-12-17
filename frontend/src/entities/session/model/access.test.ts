import {describe, expect, it} from 'vitest';

import type {Me} from '../api/me';
import {
    firstPagePath,
    formatRoles,
    hasPage,
    hasPermission,
    menuSections,
    sortedPages,
} from './access';

const me: Me = {
    id: 1,
    username: 'ivanov',
    full_name: 'Иванов Иван Иванович',
    email: '',
    is_superuser: false,
    roles: [{code: 'teacher', name: 'Преподаватель'}],
    permissions: ['stroevki.create'],
    pages: [
        {
            code: 'personnel-cadets',
            title: 'Курсанты',
            path: '/personnel/cadets',
            icon: 'users',
            order: 21,
            group: 'Личный состав',
        },
        {code: 'profile', title: 'Профиль', path: '/profile', icon: 'user', order: 10, group: ''},
        {
            code: 'personnel-employees',
            title: 'Сотрудники',
            path: '/personnel/employees',
            icon: 'users',
            order: 22,
            group: 'Личный состав',
        },
        {code: 'stroevki', title: 'Строевки', path: '/stroevki', icon: 'clipboard', order: 30, group: ''},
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
        expect(sortedPages(me).map((page) => page.code)).toEqual([
            'profile',
            'personnel-cadets',
            'personnel-employees',
            'stroevki',
        ]);
    });

    it('секции меню: страницы с group собираются в одну группу', () => {
        const sections = menuSections(sortedPages(me));

        expect(
            sections.map((section) =>
                section.type === 'page'
                    ? {type: 'page', codes: [section.page.code]}
                    : {
                          type: 'group',
                          title: section.title,
                          codes: section.pages.map((page) => page.code),
                      },
            ),
        ).toEqual([
            {type: 'page', codes: ['profile']},
            {
                type: 'group',
                title: 'Личный состав',
                codes: ['personnel-cadets', 'personnel-employees'],
            },
            {type: 'page', codes: ['stroevki']},
        ]);
    });

    it('секции меню: пустой список страниц — пустое меню', () => {
        expect(menuSections([])).toEqual([]);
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

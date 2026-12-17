import {NavLink, Stack} from '@mantine/core';
import {createElement, useState} from 'react';
import {Link, useLocation} from 'react-router-dom';

import {menuSections, sortedPages, useMe, type MePage} from '@entities/session';
import {getPageIcon} from '@shared/lib/icons';

interface AppNavbarProps {
    /** Вызывается при переходе — на мобильных закрывает меню. */
    onNavigate?: () => void;
}

/** Активен ли пункт меню для текущего адреса. */
function isActivePath(pathname: string, pagePath: string): boolean {
    return pathname === pagePath || pathname.startsWith(`${pagePath}/`);
}

interface NavGroupProps {
    title: string;
    pages: MePage[];
    pathname: string;
    onNavigate?: () => void;
}

/**
 * Раскрывающаяся группа меню: страницы с общим `Page.group`
 * (например, «Личный состав» → «Курсанты / Сотрудники / Работники»).
 */
function NavGroup({title, pages, pathname, onNavigate}: NavGroupProps) {
    const active = pages.some((page) => isActivePath(pathname, page.path));
    // null — состояние по умолчанию: группа раскрыта, пока в ней текущая страница;
    // ручное сворачивание/разворачивание запоминаем
    const [toggled, setToggled] = useState<boolean | null>(null);
    const opened = toggled ?? active;
    const Icon = getPageIcon(pages[0].icon);

    return (
        <NavLink
            label={title}
            // createElement, а не JSX: компонент получаем из реестра иконок
            // (иначе react-hooks/static-components ругается на создание в рендере)
            leftSection={createElement(Icon, {size: 18})}
            opened={opened}
            onChange={setToggled}
            childrenOffset={28}
        >
            {pages.map((page) => (
                <NavLink
                    key={page.code}
                    component={Link}
                    to={page.path}
                    label={page.title}
                    active={isActivePath(pathname, page.path)}
                    onClick={onNavigate}
                />
            ))}
        </NavLink>
    );
}

/** Меню разделов — строится по `pages` из `GET /api/auth/me` (группы — по `Page.group`). */
export function AppNavbar({onNavigate}: AppNavbarProps) {
    const {data: me} = useMe();
    const location = useLocation();
    const sections = menuSections(sortedPages(me));

    return (
        <Stack gap={2}>
            {sections.map((section) => {
                if (section.type === 'group') {
                    return (
                        <NavGroup
                            key={`group:${section.title}`}
                            title={section.title}
                            pages={section.pages}
                            pathname={location.pathname}
                            onNavigate={onNavigate}
                        />
                    );
                }

                const {page} = section;
                const Icon = getPageIcon(page.icon);
                return (
                    <NavLink
                        key={page.code}
                        component={Link}
                        to={page.path}
                        label={page.title}
                        leftSection={<Icon size={18}/>}
                        active={isActivePath(location.pathname, page.path)}
                        onClick={onNavigate}
                    />
                );
            })}
        </Stack>
    );
}

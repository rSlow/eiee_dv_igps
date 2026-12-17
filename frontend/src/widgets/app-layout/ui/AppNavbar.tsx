import {NavLink, Stack} from '@mantine/core';
import {Link, useLocation} from 'react-router-dom';

import {sortedPages, useMe} from '@entities/session';
import {getPageIcon} from '@shared/lib/icons';

interface AppNavbarProps {
    /** Вызывается при переходе — на мобильных закрывает меню. */
    onNavigate?: () => void;
}

/** Активен ли пункт меню для текущего адреса. */
function isActivePath(pathname: string, pagePath: string): boolean {
    return pathname === pagePath || pathname.startsWith(`${pagePath}/`);
}

/** Меню разделов — строится по `pages` из `GET /api/auth/me`. */
export function AppNavbar({onNavigate}: AppNavbarProps) {
    const {data: me} = useMe();
    const location = useLocation();
    const pages = sortedPages(me);

    return (
        <Stack gap={2}>
            {pages.map((page) => {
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

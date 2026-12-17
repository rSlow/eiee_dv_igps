import {Navigate, Outlet, useLocation} from 'react-router-dom';

import {useIsAuthenticated} from '@shared/api';

/**
 * Guard авторизации: без токена сессии уводит на `/login`,
 * запоминая исходный адрес в `?next=...`.
 */
export function RequireAuth() {
    const isAuthenticated = useIsAuthenticated();
    const location = useLocation();

    if (!isAuthenticated) {
        const next = `${location.pathname}${location.search}`;
        const target =
            next && next !== '/' ? `/login?next=${encodeURIComponent(next)}` : '/login';
        return <Navigate to={target} replace/>;
    }

    return <Outlet/>;
}

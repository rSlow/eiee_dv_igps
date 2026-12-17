import {Alert, Container} from '@mantine/core';
import {Suspense, useMemo} from 'react';
import {Navigate, useLocation, useRoutes, type RouteObject} from 'react-router-dom';

import {firstPagePath, hasPermission, sortedPages, useMe} from '@entities/session';
import {ForbiddenPage} from '@pages/forbidden';
import {LoginPage} from '@pages/login';
import {NotFoundPage} from '@pages/not-found';
import {getErrorMessage, useIsAuthenticated} from '@shared/api';
import {FullScreenLoader, PagePlaceholder} from '@shared/ui';
import {AppLayout} from '@widgets/app-layout';

import {pagesRegistry} from './pagesRegistry';
import {RequireAuth} from './RequireAuth';

/** Страница из реестра: ленивая загрузка + доп. проверка прав (`permissions`). */
function PageOutlet({code}: {code: string}) {
    const entry = pagesRegistry[code];
    const {data: me} = useMe();

    if (!entry) {
        return <NotFoundPage/>;
    }
    if (entry.permissions?.some((permission) => !hasPermission(me, permission))) {
        return <ForbiddenPage/>;
    }

    const Page = entry.component;
    return (
        <Suspense fallback={<FullScreenLoader variant="content"/>}>
            <Page/>
        </Suspense>
    );
}

/** Корень `/`: уводит на первую доступную пользователю страницу. */
function HomeRedirect() {
    const {data: me} = useMe();
    const path = firstPagePath(me);

    if (path === null) {
        return (
            <PagePlaceholder
                title="Нет доступных разделов"
                description="Обратитесь к администратору: вашему пользователю не назначено ни одной страницы."
            />
        );
    }
    return <Navigate to={path} replace/>;
}

/** Неизвестный адрес: 403, если путь есть в реестре (но закрыт), иначе 404. */
function FallbackRoute() {
    const location = useLocation();
    const knownPath = Object.values(pagesRegistry).some(
        (entry) => entry.path === location.pathname,
    );
    return knownPath ? <ForbiddenPage/> : <NotFoundPage/>;
}

/**
 * Маршруты приложения.
 *
 * Защищённые разделы строятся динамически по `pages` из `/api/auth/me`:
 * если страницы нет в списке пользователя, маршрута для неё нет
 * (прямой заход по адресу попадёт в `FallbackRoute` → 403).
 */
export function AppRoutes() {
    const isAuthenticated = useIsAuthenticated();
    const {data: me, isPending, error} = useMe();

    const pageRoutes = useMemo<RouteObject[]>(() => {
        if (!me) {
            return [];
        }
        return sortedPages(me)
            .filter((page) => pagesRegistry[page.code] !== undefined)
            .map((page) => ({
                path: page.path,
                element: <PageOutlet code={page.code}/>,
            }));
    }, [me]);

    const routeObjects = useMemo<RouteObject[]>(
        () => [
            {path: '/login', element: <LoginPage/>},
            {
                element: <RequireAuth/>,
                children: [
                    {
                        element: <AppLayout/>,
                        children: [
                            {index: true, element: <HomeRedirect/>},
                            ...pageRoutes,
                            {path: '*', element: <FallbackRoute/>},
                        ],
                    },
                ],
            },
        ],
        [pageRoutes],
    );

    const routesElement = useRoutes(routeObjects);

    if (isAuthenticated && isPending) {
        return <FullScreenLoader label="Загрузка профиля…"/>;
    }

    if (isAuthenticated && error) {
        return (
            <Container size="sm" py="xl">
                <Alert color="red" variant="light" title="Не удалось загрузить профиль">
                    {getErrorMessage(error)}
                </Alert>
            </Container>
        );
    }

    return routesElement;
}

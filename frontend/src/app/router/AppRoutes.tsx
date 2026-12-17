import {Alert, Container} from '@mantine/core';
import {createElement, useEffect, useMemo, useReducer, useState} from 'react';
import {Navigate, useLocation, useRoutes, type RouteObject} from 'react-router-dom';

import {firstPagePath, hasPermission, sortedPages, useMe, type Me} from '@entities/session';
import {ForbiddenPage} from '@pages/forbidden';
import {LoginPage} from '@pages/login';
import {NotFoundPage} from '@pages/not-found';
import {getErrorMessage, useIsAuthenticated} from '@shared/api';
import {FullScreenLoader, PagePlaceholder} from '@shared/ui';
import {AppLayout} from '@widgets/app-layout';

import {getLoadedPage, loadPageComponent, usePageReady} from './pageLoader';
import {pagesRegistry} from './pagesRegistry';
import {RequireAuth} from './RequireAuth';

/** Код страницы для текущего адреса (для предзагрузки чанка и данных). */
function findRouteCode(me: Me | undefined, pathname: string): string | null {
    if (me === undefined) {
        return null;
    }
    const pages = sortedPages(me).filter((page) => pagesRegistry[page.code] !== undefined);
    if (pathname === '/' || pathname === '') {
        return pages[0]?.code ?? null;
    }
    const matched = pages.find(
        (page) => pathname === page.path || pathname.startsWith(`${page.path}/`),
    );
    return matched?.code ?? null;
}

/** Страница из реестра: чанк грузится по требованию, права проверяются по `permissions`. */
function PageOutlet({code}: {code: string}) {
    const entry = pagesRegistry[code];
    const {data: me} = useMe();
    const [, refresh] = useReducer((tick: number) => tick + 1, 0);
    const Page = getLoadedPage(code);
    const allowed =
        entry !== undefined &&
        !(entry.permissions?.some((permission) => !hasPermission(me, permission)) ?? false);

    useEffect(() => {
        if (!allowed || Page !== null) {
            return;
        }
        let cancelled = false;
        void loadPageComponent(code).then((loaded) => {
            if (!cancelled && loaded !== null) {
                refresh();
            }
        });
        return () => {
            cancelled = true;
        };
    }, [allowed, Page, code]);

    if (entry === undefined) {
        return <NotFoundPage/>;
    }
    if (!allowed) {
        return <ForbiddenPage/>;
    }
    if (Page === null) {
        return <FullScreenLoader variant="content"/>;
    }
    // Компонент берётся из модульного кеша страниц (создаётся не в рендере),
    // поэтому createElement, а не JSX-переменная.
    return createElement(Page);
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
 *
 * Пока профиль и страница текущего адреса не готовы (чанк + `prefetch` данных),
 * показывается лоадер на весь экран — каркас появляется сразу с готовой страницей.
 */
export function AppRoutes() {
    const isAuthenticated = useIsAuthenticated();
    const {data: me, isPending, error} = useMe();
    const location = useLocation();
    const [booted, setBooted] = useState(false);

    const routeCode = useMemo(() => findRouteCode(me, location.pathname), [me, location.pathname]);
    const pageReady = usePageReady(routeCode);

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

    useEffect(() => {
        if (!isAuthenticated || isPending || !pageReady) {
            return;
        }
        // асинхронно, чтобы не делать синхронный setState в эффекте
        let cancelled = false;
        void Promise.resolve().then(() => {
            if (!cancelled) {
                setBooted(true);
            }
        });
        return () => {
            cancelled = true;
        };
    }, [isAuthenticated, isPending, pageReady]);

    // Стартовый лоадер: держим до готовности профиля и первой страницы.
    // После первого показа каркаса (`booted`) при переходах его уже не снимаем.
    if (isAuthenticated && (isPending || (!booted && !pageReady))) {
        return <FullScreenLoader label="Загрузка…"/>;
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

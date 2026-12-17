import {AppShell, Burger, Group, Title} from '@mantine/core';
import {useDisclosure} from '@mantine/hooks';
import {Link, Outlet} from 'react-router-dom';

import {AppNavbar} from './AppNavbar';
import {UserMenu} from './UserMenu';

/**
 * Каркас приложения: шапка, боковое меню разделов (из `/api/auth/me`) и контент.
 * На мобильных меню скрывается за бургером.
 */
export function AppLayout() {
    const [mobileOpened, {toggle: toggleMobile, close: closeMobile}] = useDisclosure();

    return (
        <AppShell
            header={{height: 56}}
            navbar={{width: 260, breakpoint: 'sm', collapsed: {mobile: !mobileOpened}}}
            padding="md"
        >
            <AppShell.Header>
                <Group h="100%" px="md" justify="space-between" wrap="nowrap">
                    {/* minWidth: 0 + flex: 1 — чтобы длинный заголовок сжимался,
                        а не вылезал из шапки на узких экранах */}
                    <Group gap="sm" wrap="nowrap" style={{minWidth: 0, flex: 1}}>
                        <Burger
                            opened={mobileOpened}
                            onClick={toggleMobile}
                            hiddenFrom="sm"
                            size="sm"
                            aria-label="Меню разделов"
                        />
                        <Title
                            order={4}
                            style={{
                                whiteSpace: 'nowrap',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                minWidth: 0,
                            }}
                        >
                            <Link to="/" style={{color: 'inherit', textDecoration: 'none'}}>
                                Электронная информационная образовательная среда
                            </Link>
                        </Title>
                    </Group>
                    <UserMenu/>
                </Group>
            </AppShell.Header>

            <AppShell.Navbar p="xs">
                <AppNavbar onNavigate={closeMobile}/>
            </AppShell.Navbar>

            <AppShell.Main>
                <Outlet/>
            </AppShell.Main>
        </AppShell>
    );
}

import {MantineProvider} from '@mantine/core';
import {DatesProvider} from '@mantine/dates';
import {ModalsProvider} from '@mantine/modals';
import {Notifications} from '@mantine/notifications';
import {QueryClientProvider} from '@tanstack/react-query';
import dayjs from 'dayjs';
import 'dayjs/locale/ru';
import type {ReactNode} from 'react';

import {A11ySync, useA11yStore} from '@features/accessibility';

import {colorSchemeManager} from './colorScheme';
import {queryClient} from './queryClient';
import {theme} from './theme';

// Русская локаль dayjs — для дат в таблицах и календарях Mantine.
dayjs.locale('ru');

interface AppProvidersProps {
    children: ReactNode;
}

/** Все провайдеры приложения: react-query, Mantine (+ даты, модалки, уведомления). */
export function AppProviders({children}: AppProvidersProps) {
    // В версии для слабовидящих цветовую схему задаёт контраст режима
    // (bw → light, wb → dark), а не выбор пользователя/системы.
    const a11yEnabled = useA11yStore((state) => state.enabled);
    const a11yContrast = useA11yStore((state) => state.contrast);
    const forcedColorScheme = a11yEnabled ? (a11yContrast === 'wb' ? 'dark' : 'light') : undefined;

    return (
        <QueryClientProvider client={queryClient}>
            <MantineProvider
                theme={theme}
                colorSchemeManager={colorSchemeManager}
                defaultColorScheme="auto"
                forceColorScheme={forcedColorScheme}
            >
                <DatesProvider settings={{locale: 'ru', firstDayOfWeek: 1, weekendDays: [0, 6]}}>
                    <ModalsProvider>
                        <A11ySync/>
                        {children}
                        <Notifications position="top-right"/>
                    </ModalsProvider>
                </DatesProvider>
            </MantineProvider>
        </QueryClientProvider>
    );
}

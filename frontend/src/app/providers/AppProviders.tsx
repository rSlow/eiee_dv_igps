import {MantineProvider} from '@mantine/core';
import {DatesProvider} from '@mantine/dates';
import {ModalsProvider} from '@mantine/modals';
import {Notifications} from '@mantine/notifications';
import {QueryClientProvider} from '@tanstack/react-query';
import dayjs from 'dayjs';
import 'dayjs/locale/ru';
import type {ReactNode} from 'react';

import {queryClient} from './queryClient';
import {theme} from './theme';

// Русская локаль dayjs — для дат в таблицах и календарях Mantine.
dayjs.locale('ru');

interface AppProvidersProps {
    children: ReactNode;
}

/** Все провайдеры приложения: react-query, Mantine (+ даты, модалки, уведомления). */
export function AppProviders({children}: AppProvidersProps) {
    return (
        <QueryClientProvider client={queryClient}>
            <MantineProvider theme={theme} defaultColorScheme="light">
                <DatesProvider settings={{locale: 'ru', firstDayOfWeek: 1, weekendDays: [0, 6]}}>
                    <ModalsProvider>
                        {children}
                        <Notifications position="top-right"/>
                    </ModalsProvider>
                </DatesProvider>
            </MantineProvider>
        </QueryClientProvider>
    );
}

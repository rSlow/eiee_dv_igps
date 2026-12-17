import {createTheme} from '@mantine/core';

/** Тема Mantine. Базовые настройки; палитру/шрифты уточняем по мере дизайна. */
export const theme = createTheme({
    primaryColor: 'blue',
    defaultRadius: 'md',
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
    headings: {
        fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
    },
});

/**
 * PostCSS-конфигурация Mantine 9 (postcss-preset-mantine).
 * Нужна для миксинов и функций Mantine в CSS-модулях (`rem()`, `light-dark()` и т.п.).
 * Переменные брейкпоинтов — из postcss-simple-vars (значения по умолчанию Mantine).
 */
module.exports = {
    plugins: {
        'postcss-preset-mantine': {},
        'postcss-simple-vars': {
            variables: {
                'mantine-breakpoint-xs': '36em',
                'mantine-breakpoint-sm': '48em',
                'mantine-breakpoint-md': '62em',
                'mantine-breakpoint-lg': '75em',
                'mantine-breakpoint-xl': '88em',
            },
        },
    },
};

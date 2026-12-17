import {Center, Loader, Stack, Text} from '@mantine/core';
import type {CSSProperties} from 'react';

/** Где центрировать загрузчик. */
export type LoaderVariant = 'viewport' | 'content';

interface FullScreenLoaderProps {
    /** Подпись под спиннером (например, «Загрузка профиля…»). */
    label?: string;
    /**
     * `viewport` — по центру всего экрана (до отрисовки каркаса приложения);
     * `content` — по центру области контента `AppShell.Main`. Там нельзя брать 100vh:
     * шапка и отступы Main вычитаются из 100dvh, иначе лоадер уезжает вниз-вправо
     * и появляется лишняя прокрутка (используем CSS-переменные AppShell).
     */
    variant?: LoaderVariant;
}

const HEIGHT_STYLES: Record<LoaderVariant, CSSProperties> = {
    viewport: {height: '100dvh'},
    content: {
        minHeight:
            'calc(100dvh - var(--app-shell-header-offset, 0rem) - var(--app-shell-padding, 0rem) * 2)',
    },
};

/** Загрузчик: на весь экран или по центру контента (ожидание профиля/страницы). */
export function FullScreenLoader({label, variant = 'viewport'}: FullScreenLoaderProps) {
    return (
        <Center w="100%" style={HEIGHT_STYLES[variant]}>
            <Stack align="center" gap="sm">
                <Loader/>
                {label ? (
                    <Text size="sm" c="dimmed">
                        {label}
                    </Text>
                ) : null}
            </Stack>
        </Center>
    );
}

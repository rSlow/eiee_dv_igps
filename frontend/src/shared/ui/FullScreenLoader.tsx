import {Center, Loader, Stack, Text} from '@mantine/core';

interface FullScreenLoaderProps {
    /** Подпись под спиннером (например, «Загрузка профиля…»). */
    label?: string;
}

/** Загрузчик на весь экран — для ожидания профиля/проверки сессии. */
export function FullScreenLoader({label}: FullScreenLoaderProps) {
    return (
        <Center h="100vh" w="100%">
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

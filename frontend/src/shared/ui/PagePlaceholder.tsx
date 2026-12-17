import {Container, Paper, Stack, Text, Title} from '@mantine/core';

interface PagePlaceholderProps {
    /** Заголовок страницы (как в меню). */
    title: string;
    /** Пояснение, что здесь появится. */
    description?: string;
}

/** Заглушка страницы, модуль которой ещё не реализован. */
export function PagePlaceholder({title, description}: PagePlaceholderProps) {
    return (
        <Container size="md" py="md">
            <Stack gap="md">
                <Title order={2}>{title}</Title>
                <Paper withBorder p="xl" radius="md">
                    <Text c="dimmed">
                        {description ?? 'Раздел находится в разработке.'}
                    </Text>
                </Paper>
            </Stack>
        </Container>
    );
}

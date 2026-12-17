import {Button, Container, Stack, Text, Title} from '@mantine/core';
import {Link} from 'react-router-dom';

/** 404: маршрута нет ни в реестре страниц, ни среди доступных пользователю. */
export function NotFoundPage() {
    return (
        <Container size="sm" py={80}>
            <Stack align="center" gap="sm">
                <Title order={1}>404</Title>
                <Text c="dimmed">Страница не найдена.</Text>
                <Button component={Link} to="/" variant="light">
                    На главную
                </Button>
            </Stack>
        </Container>
    );
}

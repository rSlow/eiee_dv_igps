import {Button, Container, Stack, Text, Title} from '@mantine/core';
import {Link} from 'react-router-dom';

/** 403: страница существует в реестре, но у пользователя нет к ней доступа. */
export function ForbiddenPage() {
    return (
        <Container size="sm" py={80}>
            <Stack align="center" gap="sm">
                <Title order={1}>403</Title>
                <Text c="dimmed">Недостаточно прав для доступа к этому разделу.</Text>
                <Button component={Link} to="/" variant="light">
                    На главную
                </Button>
            </Stack>
        </Container>
    );
}

import {Container, Paper, Stack, Text, Title} from '@mantine/core';
import {Navigate, useNavigate, useSearchParams} from 'react-router-dom';

import {LoginForm} from '@features/login';
import {useIsAuthenticated} from '@shared/api';

/**
 * Страница входа.
 *
 * После входа уводит на `?next=...` (если он есть) или на корень — там
 * `RequireAuth`/индексный маршрут откроет первую доступную страницу.
 */
export function LoginPage() {
    const isAuthenticated = useIsAuthenticated();
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const next = searchParams.get('next');

    if (isAuthenticated) {
        return <Navigate to={next ?? '/'} replace/>;
    }

    return (
        <Container size={420} py={80}>
            <Stack gap="lg">
                <Stack gap={4} align="center">
                    <Title order={2}>
                        Электронная информационная образовательная среда
                    </Title>
                    <Text size="sm" c="dimmed">
                        Вход в систему
                    </Text>
                </Stack>
                <Paper withBorder shadow="sm" p="xl" radius="md">
                    <LoginForm onSuccess={() => navigate(next ?? '/', {replace: true})}/>
                </Paper>
            </Stack>
        </Container>
    );
}

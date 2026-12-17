import {Alert, Badge, Container, Group, Paper, Stack, Table, Text, Title} from '@mantine/core';

import {formatRoles, sortedPages, useMe} from '@entities/session';
import {LogoutButton} from '@features/logout';
import {getErrorMessage} from '@shared/api';
import {FullScreenLoader} from '@shared/ui';

/** Страница профиля: данные учётной записи, роли, права и доступные разделы. */
export function ProfilePage() {
    const {data: me, isPending, error} = useMe();

    if (isPending) {
        return <FullScreenLoader variant="content" label="Загрузка профиля…"/>;
    }

    if (error || !me) {
        return (
            <Container size="md" py="md">
                <Alert color="red" variant="light" title="Не удалось загрузить профиль">
                    {getErrorMessage(error)}
                </Alert>
            </Container>
        );
    }

    const pages = sortedPages(me);

    return (
        <Container size="md" py="md">
            <Stack gap="lg">
                <Group justify="space-between" align="flex-start" wrap="wrap">
                    <Stack gap={4}>
                        <Title order={2}>{me.full_name || me.username}</Title>
                        <Text size="sm" c="dimmed">
                            Логин: {me.username}
                            {me.email ? ` · ${me.email}` : ''}
                            {me.phone ? ` · ${me.phone}` : ''}
                        </Text>
                    </Stack>
                    <LogoutButton/>
                </Group>

                <Paper withBorder p="md" radius="md">
                    <Stack gap="xs">
                        <Group gap="xs">
                            <Text fw={500}>Роли:</Text>
                            <Text>{formatRoles(me)}</Text>
                        </Group>
                        <Group gap="xs" align="flex-start">
                            <Text fw={500}>Права:</Text>
                            <Group gap="xs">
                                {me.permissions.length === 0 ? (
                                    <Text c="dimmed">—</Text>
                                ) : (
                                    me.permissions.map((permission) => (
                                        <Badge key={permission} variant="light">
                                            {permission}
                                        </Badge>
                                    ))
                                )}
                            </Group>
                        </Group>
                    </Stack>
                </Paper>

                <Stack gap="xs">
                    <Title order={4}>Доступные разделы</Title>
                    <Paper withBorder radius="md" style={{overflow: 'hidden'}}>
                        <Table>
                            <Table.Thead>
                                <Table.Tr>
                                    <Table.Th>Раздел</Table.Th>
                                    <Table.Th>Адрес</Table.Th>
                                    <Table.Th>Код</Table.Th>
                                </Table.Tr>
                            </Table.Thead>
                            <Table.Tbody>
                                {pages.map((page) => (
                                    <Table.Tr key={page.code}>
                                        <Table.Td>{page.title}</Table.Td>
                                        <Table.Td>{page.path}</Table.Td>
                                        <Table.Td>
                                            <Text size="sm" c="dimmed">
                                                {page.code}
                                            </Text>
                                        </Table.Td>
                                    </Table.Tr>
                                ))}
                            </Table.Tbody>
                        </Table>
                    </Paper>
                </Stack>
            </Stack>
        </Container>
    );
}

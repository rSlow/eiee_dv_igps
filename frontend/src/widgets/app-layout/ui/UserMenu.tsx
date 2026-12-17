import {Avatar, Group, Menu, Text, UnstyledButton} from '@mantine/core';
import {IconLogout, IconUser} from '@tabler/icons-react';
import {Link, useNavigate} from 'react-router-dom';

import {formatRoles, useMe} from '@entities/session';
import {useLogout} from '@features/logout';

/** Инициалы для аватара: первые буквы двух слов ФИО. */
function getInitials(name: string): string {
    return name
        .split(/\s+/)
        .filter((part) => part.length > 0)
        .slice(0, 2)
        .map((part) => part[0]?.toUpperCase() ?? '')
        .join('');
}

/** Меню пользователя в шапке: имя, профиль, выход. */
export function UserMenu() {
    const {data: me} = useMe();
    const navigate = useNavigate();
    const {logout} = useLogout();

    if (!me) {
        return null;
    }

    const displayName = me.full_name || me.username;

    return (
        // hideDetached={false}: на мобильных после переоткрытия Floating UI `hide()`
        // считал кнопку-референс скрытой и вешал на меню display: none (меню не появлялось)
        <Menu position="bottom-end" withArrow hideDetached={false}>
            <Menu.Target>
                <UnstyledButton aria-label="Меню пользователя">
                    <Group gap="xs" wrap="nowrap">
                        <Avatar radius="xl" size="sm" color="blue">
                            {getInitials(displayName)}
                        </Avatar>
                        <Text size="sm" visibleFrom="sm">
                            {displayName}
                        </Text>
                    </Group>
                </UnstyledButton>
            </Menu.Target>

            <Menu.Dropdown>
                <Menu.Label>
                    <Text size="sm" fw={500}>
                        {displayName}
                    </Text>
                    <Text size="xs" c="dimmed">
                        {formatRoles(me)}
                    </Text>
                </Menu.Label>
                <Menu.Divider/>
                <Menu.Item component={Link} to="/profile" leftSection={<IconUser size={14}/>}>
                    Профиль
                </Menu.Item>
                <Menu.Item
                    color="red"
                    leftSection={<IconLogout size={14}/>}
                    onClick={() => {
                        logout();
                        navigate('/login', {replace: true});
                    }}
                >
                    Выйти
                </Menu.Item>
            </Menu.Dropdown>
        </Menu>
    );
}

import {Button} from '@mantine/core';
import {IconLogout} from '@tabler/icons-react';
import {useNavigate} from 'react-router-dom';

import {useLogout} from '../model/useLogout';

/** Кнопка «Выйти»: завершает сессию и уводит на страницу входа. */
export function LogoutButton() {
    const navigate = useNavigate();
    const {logout, isPending} = useLogout();

    return (
        <Button
            variant="light"
            color="red"
            leftSection={<IconLogout size={16}/>}
            loading={isPending}
            onClick={() => {
                logout();
                navigate('/login', {replace: true});
            }}
        >
            Выйти
        </Button>
    );
}

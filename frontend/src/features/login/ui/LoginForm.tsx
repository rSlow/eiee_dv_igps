import {zodResolver} from '@hookform/resolvers/zod';
import {Alert, Button, PasswordInput, Stack, TextInput} from '@mantine/core';
import {Controller, useForm} from 'react-hook-form';

import {getErrorMessage} from '@shared/api';

import {loginSchema, type LoginFormValues} from '../model/schema';
import {useLogin} from '../model/useLogin';

interface LoginFormProps {
    /** Вызывается после успешного входа (когда токены уже сохранены). */
    onSuccess?: () => void;
}

/** Форма входа: react-hook-form + zod, ошибки API — алертом над полями. */
export function LoginForm({onSuccess}: LoginFormProps) {
    const {login, isPending, error} = useLogin();
    const {
        control,
        handleSubmit,
        formState: {errors},
    } = useForm<LoginFormValues>({
        defaultValues: {username: '', password: ''},
        resolver: zodResolver(loginSchema),
    });

    const submit = handleSubmit((values) => {
        login(values, {onSuccess});
    });

    return (
        <form onSubmit={submit} noValidate>
            <Stack gap="md">
                {error ? (
                    <Alert color="red" variant="light">
                        {getErrorMessage(error, 'Не удалось войти')}
                    </Alert>
                ) : null}

                <Controller
                    name="username"
                    control={control}
                    render={({field}) => (
                        <TextInput
                            {...field}
                            label="Логин"
                            placeholder="Введите логин"
                            autoComplete="username"
                            autoFocus
                            required
                            error={errors.username?.message}
                        />
                    )}
                />

                <Controller
                    name="password"
                    control={control}
                    render={({field}) => (
                        <PasswordInput
                            {...field}
                            label="Пароль"
                            placeholder="Введите пароль"
                            autoComplete="current-password"
                            required
                            error={errors.password?.message}
                        />
                    )}
                />

                <Button type="submit" loading={isPending} fullWidth>
                    Войти
                </Button>
            </Stack>
        </form>
    );
}

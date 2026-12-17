import {z} from 'zod';

/** Схема формы входа (валидация до отправки запроса). Вход — по e-mail или телефону. */
export const loginSchema = z.object({
    login: z
        .string()
        .trim()
        .min(1, 'Укажите e-mail или телефон')
        .max(150, 'Слишком длинный e-mail или телефон'),
    password: z.string().min(1, 'Укажите пароль'),
});

export type LoginFormValues = z.infer<typeof loginSchema>;


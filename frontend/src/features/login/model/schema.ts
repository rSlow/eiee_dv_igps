import {z} from 'zod';

/** Схема формы входа (валидация до отправки запроса). */
export const loginSchema = z.object({
    username: z.string().min(1, 'Укажите логин').max(150, 'Слишком длинный логин'),
    password: z.string().min(1, 'Укажите пароль'),
});

export type LoginFormValues = z.infer<typeof loginSchema>;

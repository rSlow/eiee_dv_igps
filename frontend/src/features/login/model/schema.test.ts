import {describe, expect, it} from 'vitest';

import {loginSchema} from './schema';

describe('loginSchema', () => {
    it('принимает e-mail или телефон и обрезает пробелы', () => {
        const parsed = loginSchema.parse({login: '  ivanov@example.ru  ', password: 'secret'});

        expect(parsed.login).toBe('ivanov@example.ru');
    });

    it('требует e-mail/телефон и пароль', () => {
        const result = loginSchema.safeParse({login: '   ', password: ''});

        expect(result.success).toBe(false);
        const messages = result.error?.issues.map((issue) => issue.message) ?? [];
        expect(messages).toContain('Укажите e-mail или телефон');
        expect(messages).toContain('Укажите пароль');
    });
});

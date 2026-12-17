import {describe, expect, it} from 'vitest';

import {
    getErrorCode,
    getErrorMessage,
    getValidationIssues,
    isApiErrorBody,
    NETWORK_ERROR_MESSAGE,
} from './errors';

describe('разбор единого формата ошибок API', () => {
    it('узнаёт тело {code, message, details}', () => {
        expect(
            isApiErrorBody({code: 'invalid_credentials', message: 'Неверный логин или пароль'}),
        ).toBe(true);
    });

    it('не считает форматом ошибки посторонние значения', () => {
        expect(isApiErrorBody(null)).toBe(false);
        expect(isApiErrorBody('error')).toBe(false);
        expect(isApiErrorBody({message: 'без кода'})).toBe(false);
    });

    it('достаёт сообщение из тела ошибки', () => {
        expect(getErrorMessage({code: 'not_found', message: 'Токен не найден'})).toBe(
            'Токен не найден',
        );
    });

    it('для прочих ошибок берёт message или fallback', () => {
        expect(getErrorMessage(new Error('сеть недоступна'))).toBe('сеть недоступна');
        expect(getErrorMessage(undefined)).toBe('Не удалось выполнить запрос');
    });

    it('TypeError от fetch (запрос не дошёл) → понятное сообщение о связи', () => {
        expect(getErrorMessage(new TypeError('Failed to fetch'))).toBe(NETWORK_ERROR_MESSAGE);
    });

    it('достаёт замечания валидации из details', () => {
        const issues = getValidationIssues({
            code: 'validation_error',
            message: 'Ошибка валидации',
            details: [{loc: ['body', 'expires_at'], message: 'Дата уже прошла', type: 'value_error'}],
        });
        expect(issues).toHaveLength(1);
        expect(issues[0]?.message).toBe('Дата уже прошла');
    });

    it('код ошибки возвращается только для тела ошибки', () => {
        expect(getErrorCode({code: 'permission_denied', message: 'Нет прав'})).toBe(
            'permission_denied',
        );
        expect(getErrorCode(new Error('x'))).toBeUndefined();
    });
});

/**
 * Единый формат ошибок бэкенда (`apps.core.errors`):
 * `{code, message, details}` — для всех статусов >= 400, включая 422 и 429.
 */
export interface ApiErrorBody {
    code: string;
    message: string;
    details?: unknown;
}

/** Ошибка валидации из `details` (422): элемент списка pydantic/ninja. */
export interface ValidationIssue {
    loc?: Array<string | number>;
    message?: string;
    type?: string;
}

/** Проверка, что значение похоже на тело ошибки нашего API. */
export function isApiErrorBody(value: unknown): value is ApiErrorBody {
    if (typeof value !== 'object' || value === null) {
        return false;
    }
    const candidate = value as Record<string, unknown>;
    return typeof candidate.code === 'string' && typeof candidate.message === 'string';
}

/** Человекочитаемое сообщение из любой ошибки запроса. */
export function getErrorMessage(error: unknown, fallback = 'Не удалось выполнить запрос'): string {
    if (isApiErrorBody(error)) {
        return error.message || fallback;
    }
    if (error instanceof Error && error.message) {
        return error.message;
    }
    if (typeof error === 'string' && error) {
        return error;
    }
    return fallback;
}

/** Список замечаний валидации (для подсветки полей формы). */
export function getValidationIssues(error: unknown): ValidationIssue[] {
    if (!isApiErrorBody(error) || !Array.isArray(error.details)) {
        return [];
    }
    return error.details as ValidationIssue[];
}

/** Код ошибки нашего API (или undefined для прочих ошибок). */
export function getErrorCode(error: unknown): string | undefined {
    return isApiErrorBody(error) ? error.code : undefined;
}

"""Единый формат ошибок API.

Любой ответ с кодом >= 400 отдаётся в одном виде::

    {"code": "validation_error", "message": "Ошибка валидации запроса", "details": [...]}

`code` — машиночитаемый код (по нему фронт решает, что показать), `message` —
текст для пользователя, `details` — произвольный JSON (например, ошибки по
строкам импорта Excel). Штатные ответы ninja вида `{"detail": ...}` и
HTML-страницы ошибок Django наружу не уходят.

Для бизнес-ошибок используется `APIError`::

    raise APIError("stroevka_not_submitted", "Строевка ещё не подана", status_code=409)
"""
import logging
from typing import Any

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import HttpError, Throttled, ValidationError

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Ожидаемая ошибка, которую безопасно показать пользователю."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int = 400,
        details: Any = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(message)


# Код по умолчанию для стандартных HTTP-статусов, когда свой код не передан.
_STATUS_CODES = {
    400: "bad_request",
    401: "authentication_error",
    403: "permission_denied",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    429: "throttled",
}

# Тексты для стандартных HTTP-ошибок (в ninja они английские).
_STATUS_MESSAGES = {
    401: "Требуется авторизация",
    403: "Недостаточно прав",
    404: "Не найдено",
    429: "Слишком много запросов, попробуйте позже",
}


def _error_response(
    api: NinjaAPI,
    request: HttpRequest,
    *,
    status: int,
    code: str,
    message: str,
    details: Any = None,
) -> HttpResponse:
    payload = {"code": code, "message": message, "details": details}
    return api.create_response(request, payload, status=status)


def register_exception_handlers(api: NinjaAPI) -> None:
    """Подключает единый формат ошибок к экземпляру NinjaAPI."""

    @api.exception_handler(APIError)
    def _api_error(request: HttpRequest, exc: APIError) -> HttpResponse:
        return _error_response(
            api,
            request,
            status=exc.status_code,
            code=exc.code,
            message=exc.message,
            details=exc.details,
        )

    @api.exception_handler(ValidationError)
    def _validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
        details = [
            {
                "loc": [str(part) for part in error.get("loc", ())],
                "message": error.get("msg", ""),
                "type": error.get("type"),
            }
            for error in exc.errors
        ]
        return _error_response(
            api,
            request,
            status=422,
            code="validation_error",
            message="Ошибка валидации запроса",
            details=details,
        )

    @api.exception_handler(Throttled)
    def _throttled(request: HttpRequest, exc: Throttled) -> HttpResponse:
        return _error_response(
            api,
            request,
            status=429,
            code="throttled",
            message=_STATUS_MESSAGES[429],
            details={"retry_after": exc.wait},
        )

    @api.exception_handler(HttpError)
    def _http_error(request: HttpRequest, exc: HttpError) -> HttpResponse:
        code = _STATUS_CODES.get(exc.status_code, "http_error")
        message = _STATUS_MESSAGES.get(exc.status_code, exc.message)
        return _error_response(
            api, request, status=exc.status_code, code=code, message=message
        )

    @api.exception_handler(Http404)
    def _not_found(request: HttpRequest, exc: Http404) -> HttpResponse:
        return _error_response(
            api, request, status=404, code="not_found", message=_STATUS_MESSAGES[404]
        )

    @api.exception_handler(PermissionDenied)
    def _permission_denied(request: HttpRequest, exc: PermissionDenied) -> HttpResponse:
        return _error_response(
            api,
            request,
            status=403,
            code="permission_denied",
            message=_STATUS_MESSAGES[403],
        )

    @api.exception_handler(Exception)
    def _unhandled(request: HttpRequest, exc: Exception) -> HttpResponse:
        logger.exception("Необработанная ошибка API: %s %s", request.method, request.path)
        # В DEBUG кладём текст исключения в details, чтобы он был виден на фронте.
        details = str(exc) if settings.DEBUG else None
        return _error_response(
            api,
            request,
            status=500,
            code="internal_error",
            message="Внутренняя ошибка сервера",
            details=details,
        )

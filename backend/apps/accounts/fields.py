"""Поля моделей приложения accounts."""
from typing import ClassVar

from django.core.exceptions import ValidationError
from django.db import models

from .phone import InvalidPhoneError, normalize_phone


class PhoneField(models.CharField):
    """Телефон в формате +7XXXXXXXXXX; пустое значение хранится как NULL.

    Ввод нормализуется при валидации (:meth:`to_python` — вызывается в том числе
    из форм админки) и при сохранении (:meth:`pre_save`): «8 (999) 123-45-67»
    превращается в «+79991234567». Подробности — в `apps/accounts/phone.py`.
    """

    description = "телефон в формате +7XXXXXXXXXX"
    default_error_messages: ClassVar[dict[str, str]] = {
        "invalid": "Укажите телефон в формате +7XXXXXXXXXX, например +7 999 123-45-67",
    }

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", 12)
        super().__init__(*args, **kwargs)

    def to_python(self, value):
        value = super().to_python(value)
        if value in self.empty_values:
            return None
        return self._normalize(value)

    def pre_save(self, model_instance, add):
        value = super().pre_save(model_instance, add)
        normalized = None if value in self.empty_values else self._normalize(value)
        setattr(model_instance, self.attname, normalized)
        return normalized

    def _normalize(self, value: str) -> str:
        try:
            return normalize_phone(value)
        except InvalidPhoneError as error:
            raise ValidationError(self.error_messages["invalid"], code="invalid") from error

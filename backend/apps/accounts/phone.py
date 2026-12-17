"""Нормализация телефонных номеров к формату +7XXXXXXXXXX."""
import re

# В номере допустимы только цифры и разделители: пробелы, скобки, «+», дефис, точка.
_ALLOWED_CHARS = re.compile(r"^[0-9\s()+\-.]+$")

# Разделители при разборе отбрасываем.
_NON_DIGITS = re.compile(r"[^0-9]")

# Российский номер: 11 цифр, первая — код страны 7.
PHONE_DIGITS = 11


class InvalidPhoneError(ValueError):
    """Номер не удаётся привести к виду +7XXXXXXXXXX."""


def normalize_phone(value: str) -> str:
    """Приводит номер к виду ``+7XXXXXXXXXX``.

    Понимает записи «+7 (999) 123-45-67», «8 999 123 45 67», «79991234567»,
    «9991234567» — всё это даёт ``+79991234567``. Буквы и прочие символы,
    кроме цифр и разделителей, — ошибка :class:`InvalidPhoneError`.
    """
    raw = str(value).strip()
    if not _ALLOWED_CHARS.match(raw):
        raise InvalidPhoneError(value)

    digits = _NON_DIGITS.sub("", raw)
    if len(digits) == 10:
        digits = f"7{digits}"
    elif len(digits) == PHONE_DIGITS and digits[0] == "8":
        digits = f"7{digits[1:]}"
    if len(digits) != PHONE_DIGITS or digits[0] != "7":
        raise InvalidPhoneError(value)

    return f"+{digits}"

"""Тесты нормализации телефонов (`apps/accounts/phone.py`)."""
import pytest

from apps.accounts.phone import InvalidPhoneError, normalize_phone


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+79991234567", "+79991234567"),
        ("+7 (999) 123-45-67", "+79991234567"),
        ("8 (999) 123-45-67", "+79991234567"),
        ("89991234567", "+79991234567"),
        ("79991234567", "+79991234567"),
        ("9991234567", "+79991234567"),
        (" 8 999 123 45 67 ", "+79991234567"),
        ("+7.999.123.45.67", "+79991234567"),
    ],
)
def test_normalize_phone_formats(raw, expected):
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize(
    "raw",
    ["", "   ", "123", "12345", "+1 999 123-45-67", "799912345678", "abc", "+7999123456a"],
)
def test_normalize_phone_rejects_invalid(raw):
    with pytest.raises(InvalidPhoneError):
        normalize_phone(raw)

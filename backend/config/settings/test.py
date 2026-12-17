"""Настройки для pytest (быстрый хешер паролей и прочие ускорения тестов)."""
from .base import *

ALLOWED_HOSTS = ["*"]

# В тестах не нужна криптостойкость хеширования паролей: MD5 ускоряет фабрики
# в десятки раз. На прод/дев этот файл не используется.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

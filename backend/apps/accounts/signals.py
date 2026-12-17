"""Сигналы RBAC: любое изменение ролей/прав/страниц сбрасывает кеш доступов."""
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

from .models import Page, Permission, Role, User, UserRole
from .services import bump_rbac_epoch


@receiver(post_save, sender=User)
@receiver(post_delete, sender=User)
@receiver(post_save, sender=Role)
@receiver(post_delete, sender=Role)
@receiver(post_save, sender=UserRole)
@receiver(post_delete, sender=UserRole)
@receiver(post_save, sender=Permission)
@receiver(post_delete, sender=Permission)
@receiver(post_save, sender=Page)
@receiver(post_delete, sender=Page)
def _rbac_changed(sender, **kwargs) -> None:
    bump_rbac_epoch()


@receiver(m2m_changed, sender=Role.permissions.through)
@receiver(m2m_changed, sender=Role.pages.through)
def _rbac_m2m_changed(sender, action: str, **kwargs) -> None:
    if action in ("post_add", "post_remove", "post_clear"):
        bump_rbac_epoch()

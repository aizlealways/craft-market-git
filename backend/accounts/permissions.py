from rest_framework.permissions import BasePermission

from catalog.models import Master

from .roles import MANAGERS_GROUP, MASTERS_GROUP


def master_of(user):
    """Профиль мастера или None: мастер состоит в группе «Мастера» и имеет профиль."""
    if not user.is_authenticated or not user.groups.filter(name=MASTERS_GROUP).exists():
        return None
    return Master.objects.filter(user=user).first()


def is_manager(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=MANAGERS_GROUP).exists()
    )


def role_of(user):
    if is_manager(user):
        return "manager"
    if master_of(user) is not None:
        return "master"
    return "buyer"


class IsMaster(BasePermission):
    """API мастерской — только мастерам. Профиль кладётся в request.master."""

    message = "Раздел доступен только мастерам."

    def has_permission(self, request, view):
        request.master = master_of(request.user)
        return request.master is not None


class IsManager(BasePermission):
    """API отчётов — менеджерам и администраторам."""

    message = "Отчёты доступны только менеджерам."

    def has_permission(self, request, view):
        return is_manager(request.user)

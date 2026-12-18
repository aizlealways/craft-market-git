from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from accounts.roles import MANAGERS_GROUP


def manager_required(view):
    """Отчёты доступны менеджерам (группа «Менеджеры») и администраторам.

    Анонимного отправляет на вход, остальным отвечает 403.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not (user.is_superuser or user.groups.filter(name=MANAGERS_GROUP).exists()):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper
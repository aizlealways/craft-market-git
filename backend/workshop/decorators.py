from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from accounts.roles import MASTERS_GROUP
from catalog.models import Master


def master_required(view):
    """Пускает только мастеров: вошедшего пользователя из группы «Мастера» с профилем.

    Анонимного отправляет на вход, остальным отвечает 403.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        master = Master.objects.filter(user=request.user).first()
        in_group = request.user.groups.filter(name=MASTERS_GROUP).exists()
        if master is None or not in_group:
            raise PermissionDenied
        request.master = master
        return view(request, *args, **kwargs)

    return wrapper
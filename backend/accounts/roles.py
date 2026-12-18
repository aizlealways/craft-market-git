from django.contrib.auth.models import Group, Permission
from django.db.models import Q

MASTERS_GROUP = "Мастера"
MANAGERS_GROUP = "Менеджеры"

# Менеджер работает в admin panel: заказы и позиции — просмотр и изменение,
# изделия — только просмотр. Остальных разделов у него нет.
MANAGER_PERMISSIONS = [
    ("orders", "view_order"),
    ("orders", "change_order"),
    ("orders", "view_orderitem"),
    ("orders", "change_orderitem"),
    ("catalog", "view_product"),
]


def ensure_groups():
    """Создаёт группы «Мастера» и «Менеджеры» и выдаёт менеджерам права."""
    masters, _ = Group.objects.get_or_create(name=MASTERS_GROUP)
    managers, _ = Group.objects.get_or_create(name=MANAGERS_GROUP)

    query = Q()
    for app_label, codename in MANAGER_PERMISSIONS:
        query |= Q(content_type__app_label=app_label, codename=codename)
    managers.permissions.set(Permission.objects.filter(query))
    return masters, managers
"""Общие данные для тестов API: два мастера, покупатель, менеджер и заказ."""
from decimal import Decimal

from django.contrib.auth import get_user_model

from accounts.roles import ensure_groups
from catalog.models import Category, Master, Material, Product
from orders.services import create_order

User = get_user_model()

PASSWORD = "Str0ng-pass-123"
ORDER_DATA = {"full_name": "Иван Иванов", "phone": "+79990000000", "address": "Москва"}


def make_data(cls):
    masters_group, managers_group = ensure_groups()
    cls.category = Category.objects.create(name="Посуда", slug="posuda")
    cls.material = Material.objects.create(name="Керамика")
    cls.masters, cls.products = [], []
    for number, name, price in ((1, "Кружка «Утро»", "100"), (2, "Ваза", "500")):
        user = User.objects.create_user(f"master{number}", password=PASSWORD)
        user.groups.add(masters_group)
        master = Master.objects.create(user=user, name=f"Мастерская {number}")
        cls.masters.append(master)
        cls.products.append(Product.objects.create(
            master=master, category=cls.category, material=cls.material,
            name=name, price=Decimal(price), stock=5,
        ))
    cls.buyer = User.objects.create_user("buyer", password=PASSWORD)
    cls.other = User.objects.create_user("other", password=PASSWORD)
    cls.manager = User.objects.create_user("manager", password=PASSWORD, is_staff=True)
    cls.manager.groups.add(managers_group)
    cls.order = create_order(cls.buyer, {p.pk: 1 for p in cls.products}, ORDER_DATA)


def login(client, username):
    """Получает JWT через API и ставит его в заголовок клиента."""
    response = client.post("/api/auth/token/", {"username": username, "password": PASSWORD})
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

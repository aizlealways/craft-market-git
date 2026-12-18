from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.roles import ensure_groups
from catalog.models import Category, Master, Material, Product

from .models import Order, OrderItem
from .services import OrderError, change_item_status, create_order

User = get_user_model()

PASSWORD = "Str0ng-pass-123"
ORDER_DATA = {"full_name": "Иван Иванов", "phone": "+79990000000", "address": "Москва"}


class OrderStatusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        _, managers = ensure_groups()
        category = Category.objects.create(name="Посуда", slug="posuda")
        material = Material.objects.create(name="Керамика")
        masters = []
        for number in (1, 2):
            user = User.objects.create_user(f"master{number}", password=PASSWORD)
            masters.append(Master.objects.create(user=user, name=f"Мастерская {number}"))
        cls.mug = Product.objects.create(
            master=masters[0], category=category, material=material,
            name="Кружка", price=Decimal("100"), stock=5,
        )
        cls.vase = Product.objects.create(
            master=masters[1], category=category, material=material,
            name="Ваза", price=Decimal("500"), stock=2,
        )
        cls.buyer = User.objects.create_user("buyer", password=PASSWORD)
        manager = User.objects.create_user("manager", password=PASSWORD, is_staff=True)
        manager.groups.add(managers)

    def make_order(self):
        return create_order(
            self.buyer, {self.mug.pk: 2, self.vase.pk: 1}, ORDER_DATA
        )

    def test_manager_sees_orders_but_not_users(self):
        self.client.login(username="manager", password=PASSWORD)
        orders_page = self.client.get(reverse("admin:orders_order_changelist"))
        users_page = self.client.get(reverse("admin:accounts_user_changelist"))
        self.assertEqual(orders_page.status_code, 200)
        self.assertEqual(users_page.status_code, 403)

    def test_buyer_cannot_open_admin(self):
        self.client.login(username="buyer", password=PASSWORD)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)

    def test_invalid_transition_is_rejected(self):
        item = self.make_order().items.first()
        with self.assertRaises(OrderError):
            change_item_status(item, OrderItem.Status.SHIPPED)
        item.refresh_from_db()
        self.assertEqual(item.status, OrderItem.Status.NEW)

    def test_one_confirmed_item_puts_order_in_progress(self):
        order = self.make_order()
        change_item_status(order.items.first(), OrderItem.Status.CONFIRMED)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.IN_PROGRESS)

    def test_all_items_delivered_completes_order(self):
        order = self.make_order()
        for item in order.items.all():
            for status in (
                OrderItem.Status.CONFIRMED,
                OrderItem.Status.SHIPPED,
                OrderItem.Status.DELIVERED,
            ):
                change_item_status(item, status)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.COMPLETED)

    def test_cancelling_all_items_cancels_order_and_returns_stock(self):
        order = self.make_order()
        for item in order.items.all():
            change_item_status(item, OrderItem.Status.CANCELLED)
        order.refresh_from_db()
        self.mug.refresh_from_db()
        self.vase.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)
        self.assertEqual(self.mug.stock, 5)
        self.assertEqual(self.vase.stock, 2)

    def test_manager_action_confirms_items(self):
        order = self.make_order()
        self.client.login(username="manager", password=PASSWORD)
        self.client.post(
            reverse("admin:orders_order_changelist"),
            {"action": "confirm_items", "_selected_action": [order.pk]},
        )
        statuses = set(order.items.values_list("status", flat=True))
        self.assertEqual(statuses, {OrderItem.Status.CONFIRMED})
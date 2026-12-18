from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Master, Material, Product

from .models import Order, OrderItem

User = get_user_model()

PASSWORD = "Str0ng-pass-123"
CHECKOUT_DATA = {
    "full_name": "Иван Иванов",
    "phone": "+79990000000",
    "address": "Москва, ул. Ленина, 1",
    "comment": "",
}


class OrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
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
        User.objects.create_user("buyer", password=PASSWORD)
        User.objects.create_user("other", password=PASSWORD)

    def setUp(self):
        self.client.login(username="buyer", password=PASSWORD)

    def add_to_cart(self, product, quantity):
        self.client.post(reverse("cart:add", args=[product.pk]), {"quantity": quantity})

    def checkout(self):
        return self.client.post(reverse("orders:checkout"), CHECKOUT_DATA)

    def make_order(self):
        self.add_to_cart(self.mug, 2)
        self.checkout()
        return Order.objects.get()

    def test_checkout_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("orders:checkout"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('orders:checkout')}",
        )

    def test_checkout_creates_order_and_reduces_stock(self):
        self.add_to_cart(self.mug, 2)
        self.add_to_cart(self.vase, 1)
        response = self.checkout()

        order = Order.objects.get()
        self.assertRedirects(response, reverse("orders:detail", args=[order.pk]))
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.total, Decimal("700"))
        self.mug.refresh_from_db()
        self.vase.refresh_from_db()
        self.assertEqual(self.mug.stock, 3)
        self.assertEqual(self.vase.stock, 1)
        self.assertEqual(self.client.session["cart"], {})

    def test_order_keeps_price_snapshot(self):
        order = self.make_order()
        self.mug.price = Decimal("999")
        self.mug.save()
        self.assertEqual(order.items.get().price, Decimal("100"))

    def test_not_enough_stock_creates_nothing(self):
        self.add_to_cart(self.mug, 2)
        self.add_to_cart(self.vase, 2)
        Product.objects.filter(pk=self.vase.pk).update(stock=1)
        self.checkout()

        self.assertFalse(Order.objects.exists())
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, 5)

    def test_failure_during_checkout_rolls_back_stock(self):
        self.add_to_cart(self.mug, 2)
        with mock.patch(
            "orders.services.OrderItem.objects.bulk_create",
            side_effect=RuntimeError("сбой"),
        ):
            with self.assertRaises(RuntimeError):
                self.checkout()

        self.assertFalse(Order.objects.exists())
        self.mug.refresh_from_db()
        self.assertEqual(self.mug.stock, 5)

    def test_other_user_gets_404_for_foreign_order(self):
        order = self.make_order()
        self.client.logout()
        self.client.login(username="other", password=PASSWORD)
        response = self.client.get(reverse("orders:detail", args=[order.pk]))
        self.assertEqual(response.status_code, 404)

    def test_cancel_returns_stock(self):
        order = self.make_order()
        self.client.post(reverse("orders:cancel", args=[order.pk]))

        order.refresh_from_db()
        self.mug.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)
        self.assertEqual(self.mug.stock, 5)

    def test_cannot_cancel_after_master_confirmed(self):
        order = self.make_order()
        order.items.update(status=OrderItem.Status.CONFIRMED)
        self.client.post(reverse("orders:cancel", args=[order.pk]))

        order.refresh_from_db()
        self.mug.refresh_from_db()
        self.assertEqual(order.status, Order.Status.NEW)
        self.assertEqual(self.mug.stock, 3)
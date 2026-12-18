from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.roles import ensure_groups
from catalog.models import Category, Master, Material, Product
from orders.models import Order, OrderItem
from orders.services import create_order

User = get_user_model()

PASSWORD = "Str0ng-pass-123"
ORDER_DATA = {"full_name": "Иван Иванов", "phone": "+79990000000", "address": "Москва"}


class WorkshopTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        masters_group, _ = ensure_groups()
        cls.category = Category.objects.create(name="Посуда", slug="posuda")
        cls.material = Material.objects.create(name="Керамика")

        cls.masters = []
        cls.products = []
        for number, price in ((1, "100"), (2, "500")):
            user = User.objects.create_user(f"master{number}", password=PASSWORD)
            user.groups.add(masters_group)
            master = Master.objects.create(user=user, name=f"Мастерская {number}")
            cls.masters.append(master)
            cls.products.append(
                Product.objects.create(
                    master=master, category=cls.category, material=cls.material,
                    name=f"Изделие {number}", price=Decimal(price), stock=5,
                )
            )

        cls.buyer = User.objects.create_user("buyer", password=PASSWORD)
        cls.order = create_order(
            cls.buyer, {product.pk: 1 for product in cls.products}, ORDER_DATA
        )
        cls.own_item = cls.order.items.get(product=cls.products[0])
        cls.foreign_item = cls.order.items.get(product=cls.products[1])

    def setUp(self):
        self.client.login(username="master1", password=PASSWORD)

    def test_anonymous_is_redirected_to_login(self):
        self.client.logout()
        response = self.client.get(reverse("workshop:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_buyer_gets_403(self):
        self.client.logout()
        self.client.login(username="buyer", password=PASSWORD)
        response = self.client.get(reverse("workshop:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_master_sees_only_own_products(self):
        response = self.client.get(reverse("workshop:dashboard"))
        names = [product.name for product in response.context["products"]]
        self.assertEqual(names, ["Изделие 1"])

    def test_master_can_edit_own_product(self):
        product = self.products[0]
        response = self.client.post(
            reverse("workshop:product_edit", args=[product.pk]),
            {
                "name": "Изделие 1", "category": self.category.pk,
                "material": self.material.pk, "description": "",
                "price": "250.00", "stock": 5, "is_active": "on",
            },
        )
        self.assertRedirects(response, reverse("workshop:dashboard"))
        product.refresh_from_db()
        self.assertEqual(product.price, Decimal("250.00"))

    def test_foreign_product_edit_returns_404(self):
        response = self.client.get(
            reverse("workshop:product_edit", args=[self.products[1].pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_master_creates_product_for_himself(self):
        self.client.post(
            reverse("workshop:product_create"),
            {
                "name": "Новая кружка", "category": self.category.pk,
                "material": self.material.pk, "description": "",
                "price": "300", "stock": 3, "is_active": "on",
            },
        )
        product = Product.objects.get(name="Новая кружка")
        self.assertEqual(product.master, self.masters[0])

    def test_master_sees_only_own_order_items(self):
        response = self.client.get(reverse("workshop:items"))
        names = {item.product_name for item, _ in response.context["rows"]}
        self.assertEqual(names, {"Изделие 1"})

    def test_master_changes_status_of_own_item(self):
        self.client.post(
            reverse("workshop:item_status", args=[self.own_item.pk]),
            {"status": OrderItem.Status.CONFIRMED},
        )
        self.own_item.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual(self.own_item.status, OrderItem.Status.CONFIRMED)
        self.assertEqual(self.order.status, Order.Status.IN_PROGRESS)

    def test_foreign_item_status_change_returns_404(self):
        response = self.client.post(
            reverse("workshop:item_status", args=[self.foreign_item.pk]),
            {"status": OrderItem.Status.CONFIRMED},
        )
        self.assertEqual(response.status_code, 404)
        self.foreign_item.refresh_from_db()
        self.assertEqual(self.foreign_item.status, OrderItem.Status.NEW)

    def test_invalid_transition_is_not_applied(self):
        self.client.post(
            reverse("workshop:item_status", args=[self.own_item.pk]),
            {"status": OrderItem.Status.DELIVERED},
        )
        self.own_item.refresh_from_db()
        self.assertEqual(self.own_item.status, OrderItem.Status.NEW)
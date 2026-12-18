from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.roles import ensure_groups
from catalog.models import Category, Master, Material, Product
from orders.models import Order, OrderItem
from orders.services import change_item_status, create_order

User = get_user_model()

PASSWORD = "Str0ng-pass-123"
ORDER_DATA = {"full_name": "Иван Иванов", "phone": "+79990000000", "address": "Москва"}


class ReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        masters_group, managers_group = ensure_groups()
        category = Category.objects.create(name="Посуда", slug="posuda")
        material = Material.objects.create(name="Керамика")

        master_user = User.objects.create_user("master1", password=PASSWORD)
        master_user.groups.add(masters_group)
        master = Master.objects.create(user=master_user, name="Мастерская")
        mug = Product.objects.create(
            master=master, category=category, material=material,
            name="Кружка", price=Decimal("100"), stock=50,
        )
        vase = Product.objects.create(
            master=master, category=category, material=material,
            name="Ваза", price=Decimal("500"), stock=50,
        )

        buyer = User.objects.create_user("buyer", password=PASSWORD)
        manager = User.objects.create_user("manager", password=PASSWORD, is_staff=True)
        manager.groups.add(managers_group)
        User.objects.create_superuser("admin", password=PASSWORD)

        # Заказ с выручкой 700 ₽ (200 + 500).
        create_order(buyer, {mug.pk: 2, vase.pk: 1}, ORDER_DATA)

        # Отменённый заказ: в выручку не попадает.
        cancelled = create_order(buyer, {mug.pk: 1}, ORDER_DATA)
        change_item_status(cancelled.items.get(), OrderItem.Status.CANCELLED)

        # Старый заказ: вне периода по умолчанию (последние 30 дней).
        old = create_order(buyer, {mug.pk: 1}, ORDER_DATA)
        Order.objects.filter(pk=old.pk).update(
            created_at=timezone.now() - timedelta(days=40)
        )

    def login(self, username):
        self.client.login(username=username, password=PASSWORD)

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("reports:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_buyer_and_master_get_403(self):
        for username in ("buyer", "master1"):
            self.login(username)
            response = self.client.get(reverse("reports:index"))
            self.assertEqual(response.status_code, 403)
            self.client.logout()

    def test_manager_and_admin_can_open_report(self):
        for username in ("manager", "admin"):
            self.login(username)
            response = self.client.get(reverse("reports:index"))
            self.assertEqual(response.status_code, 200)
            self.client.logout()

    def test_revenue_excludes_cancelled_and_old_orders(self):
        self.login("manager")
        response = self.client.get(reverse("reports:index"))
        self.assertEqual(response.context["total_revenue"], Decimal("700"))
        self.assertEqual(response.context["total_orders"], 1)

    def test_orders_are_counted_by_status(self):
        self.login("manager")
        response = self.client.get(reverse("reports:index"))
        counts = dict(response.context["statuses"])
        self.assertEqual(counts["Новый"], 1)
        self.assertEqual(counts["Отменён"], 1)

    def test_top_products_are_sorted_by_revenue(self):
        self.login("manager")
        response = self.client.get(reverse("reports:index"))
        top = response.context["top"]
        self.assertEqual([row["name"] for row in top], ["Ваза", "Кружка"])
        self.assertEqual(top[0]["revenue"], Decimal("500"))

    def test_custom_period_includes_old_orders(self):
        self.login("manager")
        today = timezone.localdate()
        response = self.client.get(
            reverse("reports:index"),
            {"date_from": today - timedelta(days=60), "date_to": today},
        )
        self.assertEqual(response.context["total_revenue"], Decimal("800"))

    def test_invalid_period_shows_error_without_report(self):
        self.login("manager")
        today = timezone.localdate()
        response = self.client.get(
            reverse("reports:index"),
            {"date_from": today, "date_to": today - timedelta(days=5)},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertNotIn("total_revenue", response.context)

    def test_csv_export(self):
        self.login("manager")
        response = self.client.get(reverse("reports:csv"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("text/csv"))
        self.assertIn("Ваза", response.content.decode("utf-8-sig"))

    def test_csv_is_forbidden_for_buyer(self):
        self.login("buyer")
        response = self.client.get(reverse("reports:csv"))
        self.assertEqual(response.status_code, 403)
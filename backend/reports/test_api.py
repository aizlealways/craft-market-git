from django.utils import timezone
from rest_framework.test import APITestCase

from config.api_test_data import login, make_data
from orders.models import OrderItem


class ReportsApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        make_data(cls)

    def test_access(self):
        self.assertEqual(self.client.get("/api/reports/").status_code, 401)
        for username in ("buyer", "master1"):
            login(self.client, username)
            self.assertEqual(self.client.get("/api/reports/").status_code, 403)

    def test_report_skips_cancelled_items(self):
        self.order.items.filter(product=self.products[1]).update(status=OrderItem.Status.CANCELLED)
        login(self.client, "manager")
        data = self.client.get("/api/reports/").data
        self.assertEqual(data["total_revenue"], 100)
        self.assertEqual(data["total_orders"], 1)
        self.assertEqual([row["name"] for row in data["top"]], ["Кружка «Утро»"])

    def test_wrong_period_is_400(self):
        login(self.client, "manager")
        response = self.client.get("/api/reports/?date_from=2026-12-10&date_to=2026-12-01")
        self.assertEqual(response.status_code, 400)

    def test_csv(self):
        login(self.client, "manager")
        today = timezone.localdate().isoformat()
        response = self.client.get(f"/api/reports/csv/?date_from={today}&date_to={today}")
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn("Кружка «Утро»", response.content.decode("utf-8-sig"))

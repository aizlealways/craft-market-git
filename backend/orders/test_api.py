from rest_framework.test import APITestCase

from catalog.models import Product
from config.api_test_data import ORDER_DATA, login, make_data
from orders.models import Order, OrderItem


class OrdersApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        make_data(cls)

    def setUp(self):
        login(self.client, "buyer")

    def place(self, cart):
        return self.client.post("/api/orders/", {**ORDER_DATA, "cart": cart}, format="json")

    def test_order_from_two_masters(self):
        response = self.place([
            {"product_id": self.products[0].pk, "quantity": 2},
            {"product_id": self.products[1].pk, "quantity": 1},
        ])
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total"], 700)
        self.assertEqual(Product.objects.get(pk=self.products[0].pk).stock, 2)

    def test_not_enough_stock_rolls_back(self):
        response = self.place([
            {"product_id": self.products[0].pk, "quantity": 1},
            {"product_id": self.products[1].pk, "quantity": 50},
        ])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Product.objects.get(pk=self.products[0].pk).stock, 4)

    def test_price_from_client_is_ignored(self):
        response = self.client.post("/api/orders/", {
            **ORDER_DATA, "cart": [{"product_id": self.products[0].pk, "quantity": 1, "price": 1}],
        }, format="json")
        self.assertEqual(response.data["total"], 100)

    def test_foreign_order_is_404(self):
        login(self.client, "other")
        self.assertEqual(self.client.get(f"/api/orders/{self.order.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/orders/").data, [])

    def test_cancel_returns_stock(self):
        response = self.client.post(f"/api/orders/{self.order.pk}/cancel/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], Order.Status.CANCELLED)
        self.assertEqual(Product.objects.get(pk=self.products[0].pk).stock, 5)

    def test_cannot_cancel_after_master_confirmed(self):
        self.order.items.filter(product=self.products[0]).update(status=OrderItem.Status.CONFIRMED)
        response = self.client.post(f"/api/orders/{self.order.pk}/cancel/")
        self.assertEqual(response.status_code, 400)

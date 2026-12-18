from rest_framework.test import APITestCase

from config.api_test_data import login, make_data
from orders.models import Order, OrderItem


class WorkshopApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        make_data(cls)
        cls.own_item = cls.order.items.get(product=cls.products[0])
        cls.foreign_item = cls.order.items.get(product=cls.products[1])

    def setUp(self):
        login(self.client, "master1")

    def test_buyer_gets_403(self):
        login(self.client, "buyer")
        self.assertEqual(self.client.get("/api/workshop/products/").status_code, 403)

    def test_master_sees_only_own_products_and_items(self):
        products = self.client.get("/api/workshop/products/").data
        self.assertEqual([p["id"] for p in products], [self.products[0].pk])
        items = self.client.get("/api/workshop/items/").data
        self.assertEqual([i["id"] for i in items], [self.own_item.pk])
        self.assertEqual([a["status"] for a in items[0]["actions"]], ["confirmed", "cancelled"])

    def test_foreign_product_and_item_are_404(self):
        response = self.client.patch(f"/api/workshop/products/{self.products[1].pk}/", {"price": 1})
        self.assertEqual(response.status_code, 404)
        response = self.client.post(f"/api/workshop/items/{self.foreign_item.pk}/status/", {"status": "confirmed"})
        self.assertEqual(response.status_code, 404)

    def test_create_product_for_own_workshop(self):
        response = self.client.post("/api/workshop/products/", {
            "name": "Тарелка", "category": self.category.pk, "material": self.material.pk,
            "price": "350", "stock": 3,
        })
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["is_active"])
        self.assertEqual(self.masters[0].products.count(), 2)

    def test_price_must_be_positive(self):
        response = self.client.patch(f"/api/workshop/products/{self.products[0].pk}/", {"price": "0"})
        self.assertEqual(response.status_code, 400)

    def test_status_transitions(self):
        url = f"/api/workshop/items/{self.own_item.pk}/status/"
        self.assertEqual(self.client.post(url, {"status": "delivered"}).status_code, 400)
        response = self.client.post(url, {"status": "confirmed"})
        self.assertEqual(response.data["status"], OrderItem.Status.CONFIRMED)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.IN_PROGRESS)

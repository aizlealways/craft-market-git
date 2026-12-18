from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Master, Material, Product

User = get_user_model()


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user("master", password="pass12345")
        master = Master.objects.create(user=user, name="Мастерская")
        category = Category.objects.create(name="Посуда", slug="posuda")
        material = Material.objects.create(name="Керамика")
        cls.product = Product.objects.create(
            master=master, category=category, material=material,
            name="Кружка", price=Decimal("100"), stock=3,
        )

    def add(self, quantity, product=None):
        product = product or self.product
        return self.client.post(
            reverse("cart:add", args=[product.pk]), {"quantity": quantity}
        )

    def test_anonymous_can_add_to_cart(self):
        self.add(2)
        self.assertEqual(self.client.session["cart"], {str(self.product.pk): 2})

    def test_cart_is_limited_by_stock(self):
        self.add(10)
        self.assertEqual(self.client.session["cart"], {str(self.product.pk): 3})

    def test_inactive_product_cannot_be_added(self):
        self.product.is_active = False
        self.product.save()
        self.assertEqual(self.add(1).status_code, 404)

    def test_remove_from_cart(self):
        self.add(1)
        self.client.post(reverse("cart:remove", args=[self.product.pk]))
        self.assertEqual(self.client.session["cart"], {})
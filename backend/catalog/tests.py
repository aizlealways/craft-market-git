from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Category, Master, Material, Product

User = get_user_model()


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user("master", password="pass12345")
        cls.master = Master.objects.create(user=user, name="Мастерская")
        cls.category = Category.objects.create(name="Посуда", slug="posuda")
        cls.other_category = Category.objects.create(name="Декор", slug="dekor")
        cls.material = Material.objects.create(name="Керамика")

    def make_product(self, name="Кружка", price=100, stock=5, category=None, **extra):
        return Product.objects.create(
            master=self.master,
            category=category or self.category,
            material=self.material,
            name=name,
            price=Decimal(price),
            stock=stock,
            **extra,
        )

    def get_names(self, **params):
        response = self.client.get(reverse("catalog:list"), params)
        return [product.name for product in response.context["page_obj"]]

    def test_list_shows_only_active_products(self):
        self.make_product("Кружка")
        self.make_product("Скрытая", is_active=False)
        self.assertEqual(self.get_names(), ["Кружка"])

    def test_search_is_case_insensitive_for_cyrillic(self):
        self.make_product("Кружка «Утро»")
        self.make_product("Тарелка")
        self.assertEqual(self.get_names(q="КРУЖКА"), ["Кружка «Утро»"])

    def test_filter_by_category(self):
        self.make_product("Кружка")
        self.make_product("Ваза", category=self.other_category)
        self.assertEqual(self.get_names(category=self.other_category.pk), ["Ваза"])

    def test_sort_by_price_ascending(self):
        self.make_product("Дорогая", price=300)
        self.make_product("Дешёвая", price=100)
        self.make_product("Средняя", price=200)
        self.assertEqual(
            self.get_names(sort="price_asc"), ["Дешёвая", "Средняя", "Дорогая"]
        )

    def test_pagination_splits_by_twelve(self):
        for number in range(13):
            self.make_product(f"Изделие {number}")
        self.assertEqual(len(self.get_names()), 12)
        self.assertEqual(len(self.get_names(page=2)), 1)

    def test_inactive_product_page_returns_404(self):
        product = self.make_product("Скрытая", is_active=False)
        response = self.client.get(product.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_price_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.make_product("Бесплатно", price=0)
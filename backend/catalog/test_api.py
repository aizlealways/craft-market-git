from rest_framework.test import APITestCase

from config.api_test_data import make_data


class CatalogApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        make_data(cls)

    def names(self, query=""):
        response = self.client.get(f"/api/catalog/products/{query}")
        self.assertEqual(response.status_code, 200)
        return [product["name"] for product in response.data["results"]]

    def test_list_is_public(self):
        self.assertEqual(len(self.names()), 2)

    def test_search_ignores_case_in_russian(self):
        self.assertEqual(self.names("?search=УТРО"), ["Кружка «Утро»"])

    def test_filters_and_ordering(self):
        self.assertEqual(self.names(f"?master={self.masters[1].pk}"), ["Ваза"])
        self.assertEqual(self.names("?ordering=-price"), ["Ваза", "Кружка «Утро»"])
        self.products[0].stock = 0
        self.products[0].save()
        self.assertEqual(self.names("?in_stock=1"), ["Ваза"])

    def test_inactive_product_is_hidden(self):
        self.products[1].is_active = False
        self.products[1].save()
        self.assertEqual(self.names(), ["Кружка «Утро»"])
        response = self.client.get(f"/api/catalog/products/{self.products[1].pk}/")
        self.assertEqual(response.status_code, 404)

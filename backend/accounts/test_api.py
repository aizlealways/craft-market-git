from rest_framework.test import APITestCase

from config.api_test_data import PASSWORD, login, make_data


class AuthApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        make_data(cls)

    def test_register_and_login(self):
        response = self.client.post("/api/auth/register/", {
            "username": "newbuyer", "email": "new@example.com", "password": PASSWORD,
        })
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        login(self.client, "newbuyer")
        self.assertEqual(self.client.get("/api/auth/me/").data["role"], "buyer")

    def test_weak_password_is_rejected(self):
        response = self.client.post("/api/auth/register/", {"username": "x1", "password": "123"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    def test_roles(self):
        for username, role in (("buyer", "buyer"), ("master1", "master"), ("manager", "manager")):
            login(self.client, username)
            self.assertEqual(self.client.get("/api/auth/me/").data["role"], role)

    def test_me_requires_token(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

PASSWORD = "Str0ng-pass-123"


class AuthTests(TestCase):
    def register(self, **overrides):
        data = {
            "username": "buyer1",
            "email": "buyer1@example.com",
            "first_name": "Иван",
            "last_name": "Иванов",
            "phone": "+79990000000",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }
        data.update(overrides)
        return self.client.post(reverse("accounts:register"), data)

    def test_register_creates_user_and_logs_in(self):
        response = self.register()
        self.assertRedirects(response, reverse("catalog:list"))
        self.assertTrue(User.objects.filter(username="buyer1").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_register_rejects_different_passwords(self):
        response = self.register(password2="other-pass-456")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_login_with_wrong_password_fails(self):
        User.objects.create_user("buyer1", password=PASSWORD)
        self.client.post(
            reverse("accounts:login"), {"username": "buyer1", "password": "wrong"}
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_and_logout(self):
        User.objects.create_user("buyer1", password=PASSWORD)
        self.client.post(
            reverse("accounts:login"), {"username": "buyer1", "password": PASSWORD}
        )
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):

    def setUp(self):
        self.password = "SecureVibes#2026"

        self.user = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password=self.password,
        )

        self.login_url = reverse("storefront-login")
        self.register_url = reverse("storefront-register")
        self.logout_url = reverse("storefront-logout")

    def test_login_page_loads(self):
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)

    def test_registration_page_loads(self):
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)

    def test_successful_registration(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "newcustomer",
                "email": "new@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertRedirects(response, self.login_url)

        user = User.objects.get(username="newcustomer")

        self.assertTrue(user.check_password(self.password))
        self.assertNotEqual(user.password, self.password)
        self.assertFalse(user.is_staff)

    def test_duplicate_email_rejected(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "another",
                "email": "customer@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertContains(
            response,
            "An account with this email already exists.",
        )

        self.assertFalse(
            User.objects.filter(username="another").exists()
        )

    def test_successful_login(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "customer",
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_invalid_password(self):
        for password in ["wrong", "123456", "incorrect"]:
            with self.subTest(password=password):

                response = self.client.post(
                    self.login_url,
                    {
                        "username": "customer",
                        "password": password,
                    },
                )

                self.assertEqual(response.status_code, 200)
                self.assertNotIn(
                    "_auth_user_id", self.client.session
                )

    def test_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(self.logout_url)

        self.assertEqual(response.status_code, 302)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    def test_protected_pages(self):
        for name in [
            "storefront-cart",
            "storefront-orders",
        ]:
            with self.subTest(page=name):

                response = self.client.get(reverse(name))

                self.assertEqual(response.status_code, 302)
                self.assertIn(self.login_url, response.url)

    def test_customer_cannot_access_admin(self):
        self.client.force_login(self.user)

        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_weak_password_rejected(self):
        self.client.post(
            self.register_url,
            {
                "username": "weakuser",
                "email": "weak@example.com",
                "password1": "123",
                "password2": "123",
            },
        )

        self.assertFalse(
            User.objects.filter(username="weakuser").exists()
        )
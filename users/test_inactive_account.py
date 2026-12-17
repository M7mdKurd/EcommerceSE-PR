from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class InactiveAccountTests(TestCase):

    def test_inactive_customer_cannot_login(self):

        User.objects.create_user(
            username="customer",
            password="SecureVibes#2026",
            is_active=False,
        )

        response = self.client.post(
            reverse("storefront-login"),
            {
                "username": "customer",
                "password": "SecureVibes#2026",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )
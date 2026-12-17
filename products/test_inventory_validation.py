from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Products


class InventoryValidationTests(TestCase):

    def test_negative_stock_rejected_by_website(self):

        manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=10,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        self.client.force_login(manager)

        response = self.client.post(
            reverse("update-stock", args=[product.id]),
            {"stock": -5},
            follow=True,
        )

        product.refresh_from_db()

        self.assertEqual(product.stock, 10)

        self.assertContains(
            response,
            "Enter a valid non-negative stock quantity.",
        )
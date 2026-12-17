from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from rest_framework.test import APITestCase

from products.inventory_service import InventoryService
from products.models import Category, Products


class InventoryTests(APITestCase):

    def setUp(self):

        self.manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
        )

        self.product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=10,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        self.client.force_login(self.manager)

    def test_manager_can_view_inventory(self):

        response = self.client.get(
            reverse("manage-inventory")
        )

        self.assertEqual(response.status_code, 200)

    def test_customer_access_denied(self):

        self.client.force_login(self.customer)

        response = self.client.get(
            reverse("manage-inventory")
        )

        self.assertEqual(response.status_code, 403)

    def test_update_stock_to_fifty(self):

        InventoryService.update_stock(
            self.manager,
            self.product.id,
            50,
        )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 50)

    def test_zero_stock_allowed(self):

        InventoryService.update_stock(
            self.manager,
            self.product.id,
            0,
        )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 0)

    def test_invalid_stock_rejected(self):

        for quantity in [-1, -50, 1.5, 2147483648]:

            with self.subTest(quantity=quantity):

                with self.assertRaises(ValueError):

                    InventoryService.update_stock(
                        self.manager,
                        self.product.id,
                        quantity,
                    )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)

    def test_customer_cannot_update_stock(self):

        with self.assertRaises(PermissionDenied):

            InventoryService.update_stock(
                self.customer,
                self.product.id,
                50,
            )

    def test_stock_update_view(self):

        response = self.client.post(
            reverse(
                "update-stock",
                args=[self.product.id],
            ),
            {"stock": 50},
        )

        self.assertEqual(response.status_code, 302)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 50)

    def test_inventory_search(self):

        response = self.client.get(
            reverse("manage-inventory"),
            {"q": "Laptop"},
        )

        self.assertEqual(
            list(response.context["products"]),
            [self.product],
        )

    def test_api_zero_stock_allowed(self):

        self.client.force_authenticate(
            user=self.manager
        )

        response = self.client.patch(
            reverse(
                "products-detail",
                args=[self.product.id],
            ),
            {"stock": 0},
        )

        self.assertEqual(response.status_code, 200)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 0)

    def test_api_negative_stock_rejected(self):

        self.client.force_authenticate(
            user=self.manager
        )

        response = self.client.patch(
            reverse(
                "products-detail",
                args=[self.product.id],
            ),
            {"stock": -10},
        )

        self.assertEqual(response.status_code, 400)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)
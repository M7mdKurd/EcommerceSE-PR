from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Products
from products.stock_alert_service import StockAlertService
from products.inventory_service import InventoryService


class StockAlertTests(TestCase):

    def setUp(self):

        self.manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.client.force_login(self.manager)

        self.url = reverse("stock-alerts")

    def create_product(self, name, stock):

        return Products.objects.create(
            name=name,
            stock=stock,
            price=100,
            category=self.category,
        )

    def test_low_stock_boundary(self):

        for quantity in [0, 1, 4, 5, 6, 50]:

            with self.subTest(quantity=quantity):

                product = self.create_product(
                    f"Product {quantity}",
                    quantity,
                )

                alerts = StockAlertService.get_low_stock_products()

                self.assertEqual(
                    alerts.filter(pk=product.id).exists(),
                    quantity < 5,
                )

    def test_zero_stock_included(self):

        product = self.create_product("Charger", 0)

        self.assertIn(
            product,
            StockAlertService.get_low_stock_products(),
        )

    def test_sorted_by_lowest_stock(self):

        first = self.create_product("Laptop", 4)
        second = self.create_product("Headphones", 0)

        self.assertEqual(
            list(StockAlertService.get_low_stock_products()),
            [second, first],
        )

    def test_stock_summary(self):

        self.create_product("Laptop", 0)
        self.create_product("Headphones", 4)
        self.create_product("Charger", 5)

        summary = StockAlertService.get_summary()

        self.assertEqual(summary["low_stock_count"], 2)
        self.assertEqual(summary["out_of_stock_count"], 1)
        self.assertEqual(summary["healthy_stock_count"], 1)

    def test_healthy_stock_message(self):

        self.create_product("Laptop", 50)

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "All stock levels are healthy.",
        )

    def test_manager_can_view_alerts(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_customer_access_denied(self):

        self.client.force_login(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_guest_redirected(self):

        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_restock_removes_alert(self):

        product = self.create_product("Laptop", 2)

        InventoryService.update_stock(
            self.manager,
            product.id,
            50,
        )

        self.assertFalse(
            StockAlertService.get_low_stock_products()
            .filter(pk=product.id).exists()
        )

    def test_dashboard_warning(self):

        self.create_product("Laptop", 2)

        response = self.client.get(
            reverse("sales-dashboard")
        )

        self.assertContains(
            response,
            "Inventory requires attention",
        )
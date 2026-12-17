from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.urls import reverse
from rest_framework.test import APITestCase

from cart.models import CartItem
from cart.services import CartService
from orders.checkout_service import CheckoutService
from orders.models import Order
from products.models import Category, Products
from products.stock_alert_service import StockAlertService


class IntegrationTests(APITestCase):

    def setUp(self):

        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="SecureVibes#2026",
        )

        self.other = User.objects.create_user(
            username="another",
        )

        self.manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=5,
            category=self.category,
        )

    def test_search_with_spaces(self):

        response = self.client.get(
            reverse("storefront-home"),
            {"q": "  Laptop  "},
        )

        self.assertContains(response, "Laptop")

    def test_inactive_product_hidden(self):

        self.product.status = False
        self.product.save()

        response = self.client.get(
            reverse("storefront-home"),
            {"q": "Laptop"},
        )

        self.assertContains(response, "No products found.")

    def test_duplicate_email_case_insensitive(self):

        response = self.client.post(
            reverse("storefront-register"),
            {
                "username": "newuser",
                "email": "CUSTOMER@example.com",
                "password1": "SecureVibes#2026",
                "password2": "SecureVibes#2026",
            },
        )

        self.assertContains(
            response,
            "An account with this email already exists.",
        )

        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_combined_order_filter(self):

        expected = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
            order_status="pending",
        )

        Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
            order_status="delivered",
        )

        Order.objects.create(
            user=self.other,
            delivery_address="Duhok",
            order_status="pending",
        )

        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("manage-orders"),
            {
                "q": "customer",
                "status": "pending",
            },
        )

        self.assertEqual(
            list(response.context["orders"]),
            [expected],
        )

    def test_api_invalid_status_transition(self):

        order = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
            order_status="delivered",
        )

        self.client.force_authenticate(
            user=self.manager
        )

        response = self.client.post(
            f"/api/orders/{order.id}/status/",
            {"status": "pending"},
        )

        self.assertEqual(response.status_code, 400)

    def test_api_customer_cannot_update_status(self):

        order = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
        )

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            f"/api/orders/{order.id}/status/",
            {"status": "confirmed"},
        )

        self.assertEqual(response.status_code, 403)

    def test_api_customer_cannot_update_stock(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.patch(
            f"/api/products/{self.product.id}/",
            {"stock": 50},
        )

        self.assertEqual(response.status_code, 403)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_purchase_triggers_stock_alert(self):

        CartService.add_item(
            self.customer,
            self.product.id,
            1,
        )

        CheckoutService.place_order(
            self.customer,
            "Erbil",
            "DEMO-APPROVED",
        )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 4)

        self.assertIn(
            self.product,
            StockAlertService.get_low_stock_products(),
        )

        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("sales-dashboard")
        )

        self.assertContains(
            response,
            "Inventory requires attention",
        )

    def test_remaining_stock_cannot_be_oversold(self):

        CartService.add_item(
            self.customer,
            self.product.id,
            5,
        )

        CartService.add_item(
            self.other,
            self.product.id,
            5,
        )

        CheckoutService.place_order(
            self.customer,
            "Erbil",
            "DEMO-APPROVED",
        )

        with self.assertRaises(ValueError):

            CheckoutService.place_order(
                self.other,
                "Duhok",
                "DEMO-APPROVED",
            )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 0)
        self.assertEqual(Order.objects.count(), 1)

    def test_duplicate_cart_constraint(self):

        item = CartService.add_item(
            self.customer,
            self.product.id,
        )

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                CartItem.objects.create(
                    cart=item.cart,
                    product=self.product,
                    quantity=1,
                )

    def test_guest_add_to_bag_redirect(self):

        response = self.client.post(
            reverse(
                "storefront-add-to-bag",
                args=[self.product.id],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse("storefront-login"),
            response.url,
        )
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase

from cart.models import CartItem
from cart.services import CartService
from orders.checkout_service import CheckoutService
from orders.models import Order
from products.models import Category, Products

class CheckoutTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="customer",
            password="test12345",
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.product = Products.objects.create(
            name="Laptop",
            price=Decimal("500.00"),
            stock=5,
            category=self.category,
        )

        self.client.force_login(self.user)

    def place_order(self, code="DEMO-APPROVED"):

        return CheckoutService.place_order(
            self.user,
            "Erbil, Test Street",
            code,
        )

    def test_successful_checkout(self):

        CartService.add_item(
            self.user, self.product.id, 2
        )

        order = self.place_order()

        self.assertEqual(order.user, self.user)
        self.assertEqual(order.order_status, "pending")
        self.assertEqual(order.items.count(), 1)

    def test_stock_reduced(self):

        CartService.add_item(
            self.user, self.product.id, 2
        )

        self.place_order()

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 3)

    def test_cart_cleared(self):

        CartService.add_item(
            self.user, self.product.id
        )

        self.place_order()

        self.assertFalse(
            CartItem.objects.filter(
                cart__user=self.user
            ).exists()
        )

    def test_empty_cart_rejected(self):

        with self.assertRaises(ValueError):
            self.place_order()

        self.assertEqual(Order.objects.count(), 0)

    def test_invalid_payment_rejected(self):

        CartService.add_item(
            self.user, self.product.id
        )

        with self.assertRaises(ValueError):
            self.place_order("INVALID")

        self.assertEqual(Order.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_insufficient_stock_rejected(self):

        CartService.add_item(
            self.user, self.product.id, 5
        )

        self.product.stock = 2
        self.product.save()

        with self.assertRaises(ValueError):
            self.place_order()

        self.assertEqual(Order.objects.count(), 0)

    def test_historical_price_preserved(self):

        CartService.add_item(
            self.user, self.product.id, 2
        )

        order = self.place_order()

        self.product.price = Decimal("700.00")
        self.product.save()

        item = order.items.get()

        self.assertEqual(
            item.unit_price, Decimal("500.00")
        )

        self.assertEqual(
            item.item_total, Decimal("1000.00")
        )

    def test_transaction_rollback(self):

        second_product = Products.objects.create(
            name="Headphones",
            price=Decimal("100.00"),
            stock=3,
            category=self.category,
        )

        CartService.add_item(
            self.user, self.product.id, 2
        )

        CartService.add_item(
            self.user, second_product.id, 2
        )

        second_product.stock = 1
        second_product.save()

        with self.assertRaises(ValueError):
            self.place_order()

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 5)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(
            CartItem.objects.filter(
                cart__user=self.user
            ).count(), 2
        )

    def test_checkout_form_rejects_invalid_payment(self):

        CartService.add_item(
            self.user, self.product.id
        )

        response = self.client.post(
            reverse("storefront-checkout"),
            {
                "full_name": "Test Customer",
                "city": "Erbil",
                "delivery_address": "Test Street",
                "phone_number": "00000000000",
                "payment_code": "INVALID",
            },
        )

        self.assertContains(
            response, "Simulated payment declined"
        )

        self.assertEqual(Order.objects.count(), 0)

    def test_confirmation_privacy(self):

        CartService.add_item(
            self.user, self.product.id
        )

        order = self.place_order()

        other_user = User.objects.create_user(
            username="other",
            password="test12345",
        )

        self.client.force_login(other_user)

        response = self.client.get(
            reverse(
                "storefront-confirmation",
                args=[order.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_api_checkout(self):

        self.client.force_authenticate(user=self.user)

        CartService.add_item(
            self.user, self.product.id
        )

        response = self.client.post(
            "/api/orders/",
            {
                "delivery_address": "Erbil",
                "payment_code": "DEMO-APPROVED",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Order.objects.count(), 1)

    def test_api_invalid_payment(self):

        self.client.force_authenticate(user=self.user)

        CartService.add_item(
            self.user, self.product.id
        )

        response = self.client.post(
            "/api/orders/",
            {
                "delivery_address": "Erbil",
                "payment_code": "INVALID",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
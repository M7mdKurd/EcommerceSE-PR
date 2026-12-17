from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, OrderItem, OrderNotification
from orders.status_service import OrderStatusService
from products.models import Category, Products


class OrderStatusTests(TestCase):

    def setUp(self):

        self.manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
        )

        self.other = User.objects.create_user(
            username="other",
        )

        self.order = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
        )

        self.product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=3,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
        )

    def change(self, new_status):

        return OrderStatusService.change_status(
            self.manager,
            self.order.id,
            new_status,
        )

    def test_valid_order_lifecycle(self):

        for value in [
            "confirmed",
            "processing",
            "shipping",
            "delivered",
        ]:

            with self.subTest(status=value):

                order = self.change(value)

                self.assertEqual(
                    order.order_status, value
                )

    def test_invalid_transition(self):

        with self.assertRaises(ValueError):
            self.change("delivered")

    def test_delivered_cannot_return_to_pending(self):

        self.order.order_status = "delivered"
        self.order.save()

        with self.assertRaises(ValueError):
            self.change("pending")

    def test_customer_cannot_update_status(self):

        with self.assertRaises(PermissionDenied):

            OrderStatusService.change_status(
                self.customer,
                self.order.id,
                "confirmed",
            )

    def test_other_customer_cannot_cancel(self):

        with self.assertRaises(PermissionDenied):

            OrderStatusService.change_status(
                self.other,
                self.order.id,
                "cancelled",
            )

    def test_cancellation_restores_stock(self):

        self.change("cancelled")

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 5)

    def test_repeated_cancellation_rejected(self):

        self.change("cancelled")

        with self.assertRaises(ValueError):
            self.change("cancelled")

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 5)

    def test_notification_created(self):

        self.change("confirmed")

        notification = OrderNotification.objects.get(
            order=self.order
        )

        self.assertIn(
            "Confirmed", notification.message
        )

    def test_notification_visible_to_customer(self):

        self.change("confirmed")

        self.client.force_login(self.customer)

        response = self.client.get(
            reverse("storefront-orders")
        )

        self.assertContains(
            response,
            f"Order #{self.order.id} is now Confirmed.",
        )

    def test_customer_cannot_access_update_page(self):

        self.client.force_login(self.customer)

        response = self.client.post(
            reverse(
                "update-order-status",
                args=[self.order.id],
            ),
            {"status": "confirmed"},
        )

        self.assertEqual(response.status_code, 403)

    def test_cannot_cancel_shipped_order(self):

        self.order.order_status = "shipping"
        self.order.save()

        with self.assertRaises(ValueError):
            self.change("cancelled")
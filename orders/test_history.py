from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, OrderItem
from products.models import Category, Products


class OrderHistoryTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="customer",
            password="test12345",
        )

        self.other_user = User.objects.create_user(
            username="other",
            password="test12345",
        )

        self.client.force_login(self.user)

        self.url = reverse("storefront-orders")

    def create_order(self, user, status="pending"):
        return Order.objects.create(
            user=user,
            delivery_address="Erbil, Kurdistan",
            order_status=status,
        )

    def test_history_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_empty_order_history(self):
        response = self.client.get(self.url)
        self.assertContains(response, "No orders yet.")

    def test_customer_can_view_own_order(self):
        order = self.create_order(self.user)

        response = self.client.get(self.url)

        self.assertContains(
            response, f"Order #{order.id}"
        )

    def test_customer_cannot_view_other_orders(self):
        order = self.create_order(self.other_user)

        response = self.client.get(self.url)

        self.assertNotContains(
            response, f"Order #{order.id}"
        )

    def test_order_status_display(self):
        for status in [
            "pending",
            "processing",
            "shipping",
            "delivered",
            "cancelled",
        ]:
            with self.subTest(status=status):

                order = self.create_order(
                    self.user, status
                )

                response = self.client.get(self.url)

                self.assertContains(
                    response,
                    order.get_order_status_display(),
                )

    def test_newest_order_first(self):
        first = self.create_order(self.user)
        second = self.create_order(self.user)

        response = self.client.get(self.url)

        self.assertEqual(
            list(response.context["orders"]),
            [second, first],
        )

    def test_order_total(self):
        order = self.create_order(self.user)

        product = Products.objects.create(
            name="Headphones",
            price=100,
            stock=5,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=2,
        )

        response = self.client.get(self.url)

        self.assertContains(response, "$200.00")

    def test_login_required(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orders.models import Order


class OrderManagementTests(TestCase):

    def setUp(self):

        self.manager = User.objects.create_user(
            username="manager",
            is_staff=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
        )

        self.other = User.objects.create_user(
            username="another",
        )

        self.order1 = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
            order_status="pending",
        )

        self.order2 = Order.objects.create(
            user=self.other,
            delivery_address="Duhok",
            order_status="delivered",
        )

        self.url = reverse("manage-orders")
        self.client.force_login(self.manager)

    def test_manager_can_view_orders(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context["orders"]), 2
        )

    def test_customer_access_denied(self):

        self.client.force_login(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_guest_redirected(self):

        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_filter_by_status(self):

        response = self.client.get(
            self.url, {"status": "pending"}
        )

        self.assertEqual(
            list(response.context["orders"]),
            [self.order1],
        )

    def test_search_by_customer(self):

        response = self.client.get(
            self.url, {"q": "another"}
        )

        self.assertEqual(
            list(response.context["orders"]),
            [self.order2],
        )

    def test_search_by_order_number(self):

        response = self.client.get(
            self.url, {"q": str(self.order1.id)}
        )

        self.assertEqual(
            list(response.context["orders"]),
            [self.order1],
        )

    def test_no_matching_orders(self):

        response = self.client.get(
            self.url, {"q": "nonexistent"}
        )

        self.assertContains(
            response, "No matching orders found."
        )
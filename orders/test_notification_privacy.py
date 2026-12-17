from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, OrderNotification

class NotificationPrivacyTests(TestCase):

    def test_other_customer_cannot_see_notification(self):

        customer = User.objects.create_user(
            username="customer"
        )

        other = User.objects.create_user(
            username="another"
        )

        order = Order.objects.create(
            user=customer,
            delivery_address="Erbil",
        )

        OrderNotification.objects.create(
            order=order,
            message="Private order notification",
        )

        self.client.force_login(customer)

        response = self.client.get(
            reverse("storefront-orders")
        )

        self.assertContains(
            response,
            "Private order notification",
        )

        self.client.force_login(other)

        response = self.client.get(
            reverse("storefront-orders")
        )

        self.assertNotContains(
            response,
            "Private order notification",
        )
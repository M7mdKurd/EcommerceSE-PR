from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from cart.models import CartItem
from cart.services import CartService
from products.models import Category, Products


class CartSecurityTests(TestCase):

    def test_customer_cannot_remove_another_users_item(self):

        customer = User.objects.create_user(
            username="customer"
        )

        other = User.objects.create_user(
            username="another"
        )

        product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=10,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        item = CartService.add_item(
            customer, product.id, 2
        )

        self.client.force_login(other)

        self.client.post(
            reverse(
                "storefront-remove-from-bag",
                args=[item.id],
            )
        )

        self.assertTrue(
            CartItem.objects.filter(
                id=item.id
            ).exists()
        )

        item.refresh_from_db()

        self.assertEqual(item.quantity, 2)
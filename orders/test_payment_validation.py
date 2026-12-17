from django.contrib.auth.models import User
from django.test import TestCase

from cart.models import CartItem
from cart.services import CartService
from orders.checkout_service import CheckoutService
from orders.models import Order
from products.models import Category, Products


class PaymentValidationTests(TestCase):

    def test_failed_payment_preserves_cart(self):

        customer = User.objects.create_user(
            username="customer"
        )

        product = Products.objects.create(
            name="Laptop",
            price=500,
            stock=10,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        CartService.add_item(
            customer, product.id, 2
        )

        with self.assertRaises(ValueError):

            CheckoutService.place_order(
                customer,
                "Erbil",
                "INVALID",
            )

        item = CartItem.objects.get(
            cart__user=customer,
            product=product,
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(Order.objects.count(), 0)

        product.refresh_from_db()
        self.assertEqual(product.stock, 10)
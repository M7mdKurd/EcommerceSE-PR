from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from cart.models import Cart, CartItem
from cart.services import CartService
from products.models import Category, Products


class CartServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="customer",
            password="test-password",
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.product = Products.objects.create(
            name="Headphones",
            description="Wireless headphones",
            price=Decimal("100.00"),
            stock=5,
            category=self.category,
        )

    def test_add_product(self):
        item = CartService.add_item(
            self.user, self.product.id
        )

        self.assertEqual(item.quantity, 1)

    def test_add_same_product_twice(self):
        CartService.add_item(
            self.user, self.product.id
        )

        item = CartService.add_item(
            self.user, self.product.id
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_invalid_quantities(self):
        for quantity in [-5, -1, 0, 6, 100]:
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    CartService.add_item(
                        self.user,
                        self.product.id,
                        quantity,
                    )

    def test_out_of_stock(self):
        self.product.stock = 0
        self.product.save()

        with self.assertRaises(ValueError):
            CartService.add_item(
                self.user, self.product.id
            )

    def test_update_quantity(self):
        item = CartService.add_item(
            self.user, self.product.id
        )

        CartService.update_quantity(
            self.user, item.id, 3
        )

        item.refresh_from_db()

        self.assertEqual(item.quantity, 3)

    def test_cart_total(self):
        CartService.add_item(
            self.user, self.product.id, 3
        )

        cart = Cart.objects.get(user=self.user)

        self.assertEqual(
            CartService.get_total(cart),
            Decimal("300.00"),
        )

    def test_remove_product(self):
        item = CartService.add_item(
            self.user, self.product.id
        )

        CartService.remove_item(
            self.user, item.id
        )

        self.assertFalse(
            CartItem.objects.filter(id=item.id).exists()
        )

    def test_other_user_cannot_update_item(self):
        other_user = User.objects.create_user(
            username="other",
            password="test-password",
        )

        item = CartService.add_item(
            self.user, self.product.id
        )

        with self.assertRaises(CartItem.DoesNotExist):
            CartService.update_quantity(
                other_user, item.id, 2
            )

    def test_combined_quantity_exceeds_stock(self):
        CartService.add_item(
            self.user, self.product.id, 4
        )

        with self.assertRaises(ValueError):
            CartService.add_item(
                self.user, self.product.id, 2
            )

    def test_exact_stock_boundary(self):
        item = CartService.add_item(
            self.user, self.product.id, 5
        )

        self.assertEqual(item.quantity, 5)
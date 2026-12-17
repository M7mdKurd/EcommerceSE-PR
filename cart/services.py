from decimal import Decimal

from django.db import transaction

from cart.models import Cart, CartItem
from products.models import Products


class CartService:

    @staticmethod
    def validate_quantity(product, quantity):
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")

        if not product.status:
            raise ValueError("Product is unavailable.")

        if quantity > product.stock:
            raise ValueError("Not enough stock available.")

    @classmethod
    @transaction.atomic
    def add_item(cls, user, product_id, quantity=1):
        product = Products.objects.get(id=product_id)

        cls.validate_quantity(product, quantity)

        cart, _ = Cart.objects.get_or_create(user=user)

        item = CartItem.objects.filter(
            cart=cart,
            product=product,
        ).first()

        if item:
            new_quantity = item.quantity + quantity
            cls.validate_quantity(product, new_quantity)

            item.quantity = new_quantity
            item.save(update_fields=["quantity"])

        else:
            item = CartItem.objects.create(
                cart=cart,
                product=product,
                quantity=quantity,
            )

        return item

    @classmethod
    @transaction.atomic
    def update_quantity(cls, user, item_id, quantity):
        item = CartItem.objects.get(
            id=item_id,
            cart__user=user,
        )

        cls.validate_quantity(item.product, quantity)

        item.quantity = quantity
        item.save(update_fields=["quantity"])

        return item

    @staticmethod
    def remove_item(user, item_id):
        return CartItem.objects.filter(
            id=item_id,
            cart__user=user,
        ).delete()

    @staticmethod
    def get_total(cart):
        return sum(
            (item.item_total for item in cart.items.all()),
            Decimal("0.00"),
        )
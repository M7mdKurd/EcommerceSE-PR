from django.db import transaction
from django.db.models import F
from django.utils import timezone

from cart.models import Cart
from orders.models import Order, OrderItem
from products.models import Products


class CheckoutService:

    DEMO_PAYMENT_CODE = "DEMO-APPROVED"

    @classmethod
    @transaction.atomic
    def place_order(cls, user, delivery_address, payment_code):

        if not delivery_address.strip():
            raise ValueError("Delivery address is required.")

        if payment_code != cls.DEMO_PAYMENT_CODE:
            raise ValueError("Simulated payment was declined.")

        cart = Cart.objects.select_for_update().filter(
            user=user
        ).first()

        if not cart:
            raise ValueError("Your shopping bag is empty.")

        items = list(cart.items.all())

        if not items:
            raise ValueError("Your shopping bag is empty.")

        quantities = {}

        for item in items:

            if item.quantity < 1:
                raise ValueError("Invalid product quantity.")

            quantities[item.product_id] = (
                quantities.get(item.product_id, 0)
                + item.quantity
            )

        order = Order.objects.create(
            user=user,
            delivery_address=delivery_address,
            order_status="pending",
        )

        for product_id, quantity in sorted(quantities.items()):

            product = Products.objects.select_for_update().get(
                pk=product_id
            )

            updated = Products.objects.filter(
                pk=product_id,
                status=True,
                stock__gte=quantity,
            ).update(
                stock=F("stock") - quantity,
                updated_at=timezone.now(),
            )

            if not updated:
                raise ValueError(
                    f"Not enough stock for {product.name}."
                )

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=product.price,
            )

        cart.items.filter(
            pk__in=[item.pk for item in items]
        ).delete()

        return order
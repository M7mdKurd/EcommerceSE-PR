from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from orders.models import Order, OrderNotification
from products.models import Products


class OrderStatusService:

    TRANSITIONS = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["processing", "cancelled"],
        "processing": ["shipping", "cancelled"],
        "shipping": ["delivered"],
        "delivered": [],
        "cancelled": [],
    }

    @classmethod
    def allowed_statuses(cls, current_status):

        labels = dict(Order.order_status_choices)

        return [
            (value, labels[value])
            for value in cls.TRANSITIONS.get(
                current_status, []
            )
        ]

    @classmethod
    @transaction.atomic
    def change_status(cls, user, order_id, new_status):

        order = Order.objects.select_for_update().get(
            pk=order_id
        )

        if not user.is_staff:

            if order.user_id != user.id:
                raise PermissionDenied

            if new_status != "cancelled":
                raise PermissionDenied

        old_status = order.order_status

        if new_status not in cls.TRANSITIONS.get(
            old_status, []
        ):
            raise ValueError(
                "Invalid order status transition."
            )

        updated = Order.objects.filter(
            pk=order.id,
            order_status=old_status,
        ).update(
            order_status=new_status,
            updated_at=timezone.now(),
        )

        if not updated:
            raise ValueError(
                "Order status has already changed."
            )

        if new_status == "cancelled":

            for item in order.items.order_by("product_id"):

                Products.objects.filter(
                    pk=item.product_id
                ).update(
                    stock=F("stock") + item.quantity,
                    updated_at=timezone.now(),
                )

        order.refresh_from_db()

        OrderNotification.objects.create(
            order=order,
            message=(
                f"Order #{order.id} is now "
                f"{order.get_order_status_display()}."
            ),
        )

        return order
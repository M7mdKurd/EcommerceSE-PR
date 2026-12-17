from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from products.models import Products


class InventoryService:

    MAX_STOCK = 2147483647

    @classmethod
    def validate_stock(cls, quantity):

        if type(quantity) is not int:
            raise ValueError("Stock must be a whole number.")

        if quantity < 0:
            raise ValueError("Stock cannot be negative.")

        if quantity > cls.MAX_STOCK:
            raise ValueError("Stock quantity is too large.")

        return quantity

    @classmethod
    @transaction.atomic
    def update_stock(cls, user, product_id, quantity):

        if not user.is_staff:
            raise PermissionDenied

        cls.validate_stock(quantity)

        product = Products.objects.select_for_update().get(
            pk=product_id
        )

        product.stock = quantity
        product.updated_at = timezone.now()

        product.save(
            update_fields=["stock", "updated_at"]
        )

        return product
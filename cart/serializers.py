from rest_framework import serializers

from cart.models import CartItem, Cart
from cart.services import CartService
from products.models import Products
from products.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    product = ProductSerializer(read_only=True)

    price = serializers.DecimalField(
        source="item_total",
        max_digits=20,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product_id",
            "quantity",
            "price",
            "product",
        ]

    def validate_product_id(self, value):
        if not Products.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                "Product does not exist."
            )

        return value


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(
        many=True,
        read_only=True,
    )

    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "created_at",
            "total_amount",
            "items",
        ]

    def get_total_amount(self, obj):
        return CartService.get_total(obj)
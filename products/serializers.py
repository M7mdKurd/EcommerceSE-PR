from rest_framework import serializers

from products.models import Products, Category
from products.inventory_service import InventoryService


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "description",
            "count_products",
        )


class ProductSerializer(serializers.ModelSerializer):

    category_id = serializers.IntegerField()

    class Meta:
        model = Products

        fields = (
            "id",
            "category_id",
            "name",
            "description",
            "price",
            "stock",
            "image",
        )

    def validate_stock(self, value):

        try:
            return InventoryService.validate_stock(value)

        except ValueError as error:
            raise serializers.ValidationError(str(error))

    def validate_category_id(self, value):

        if not Category.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                "Invalid category."
            )

        return value

    def validate_price(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Price cannot be negative."
            )

        return value
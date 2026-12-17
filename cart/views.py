from rest_framework import viewsets, mixins, status
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from cart.models import Cart, CartItem
from cart.serializers import CartSerializer, CartItemSerializer
from cart.services import CartService
from products.models import Products


class CartViewSet(viewsets.GenericViewSet, mixins.ListModelMixin):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    @action(detail=False, methods=["post"], url_path="add")
    def add_item(self, request):
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = CartService.add_item(
                request.user,
                serializer.validated_data["product_id"],
                serializer.validated_data["quantity"],
            )

        except (ValueError, Products.DoesNotExist) as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            CartItemSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["delete"], url_path="items")
    def delete_item(self, request, pk=None):
        deleted, _ = CartService.remove_item(
            request.user,
            pk,
        )

        if not deleted:
            return Response(
                {"error": "Item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )

    @action(detail=True, methods=["put"], url_path="update")
    def update_quantity(self, request, pk=None):
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = CartItem.objects.get(
                cart_id=pk,
                cart__user=request.user,
                product_id=serializer.validated_data["product_id"],
            )

            item = CartService.update_quantity(
                request.user,
                item.id,
                serializer.validated_data["quantity"],
            )

        except CartItem.DoesNotExist:
            return Response(
                {"error": "Item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(CartItemSerializer(item).data)

    @action(detail=False, methods=["delete"], url_path="clear")
    def clear_cart(self, request):
        CartItem.objects.filter(
            cart__user=request.user
        ).delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
from rest_framework import viewsets, mixins, status
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from orders.models import Order
from orders.serializers import OrderSerializer, CheckoutSerializer
from orders.checkout_service import CheckoutService


class OrderViewSet(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin
):

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        user = self.request.user

        if user.is_staff:
            return Order.objects.all()

        return Order.objects.filter(user=user)

    def create(self, request, *args, **kwargs):

        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = CheckoutService.place_order(
                request.user,
                serializer.validated_data["delivery_address"],
                serializer.validated_data["payment_code"],
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel_order(self, request, pk=None):

        order = self.get_object()

        if order.order_status == "cancelled":
            return Response(
                {"message": "Order already cancelled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if order.order_status in ["shipping", "delivered"]:
            return Response(
                {"message": "Order cannot be cancelled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.order_status = "cancelled"
        order.save()

        for item in order.items.all():
            item.product.increase_stock(item.quantity)

        return Response(
            {"message": "Order cancelled successfully"},
            status=status.HTTP_200_OK,
        )
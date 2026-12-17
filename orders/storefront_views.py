from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from orders.models import Order


@login_required(login_url="/account/login/")
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
    "items__product",
    "notifications",
).order_by("-created_at", "-id")

    for order in orders:
        order.display_total = sum(
            (item.item_total for item in order.items.all()),
            Decimal("0.00"),
        )

    return render(
        request,
        "orders/history.html",
        {"orders": orders},
    )
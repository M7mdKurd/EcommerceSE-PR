from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import render

from orders.models import Order
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from orders.status_service import OrderStatusService


@login_required
def manage_orders(request):

    if not request.user.is_staff:
        raise PermissionDenied

    selected_status = request.GET.get("status", "")
    query = request.GET.get("q", "").strip()

    orders = Order.objects.select_related(
        "user"
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at", "-id")

    if selected_status:
        orders = orders.filter(
            order_status=selected_status
        )

    if query:

        search = Q(user__username__icontains=query)

        if query.isascii() and query.isdecimal() and len(query) <= 18:
            search |= Q(id=int(query))

        orders = orders.filter(search)

    for order in orders:
                
        order.allowed_statuses = (
            OrderStatusService.allowed_statuses(
                order.order_status
            )
        )

        order.display_total = sum(
            (item.item_total for item in order.items.all()),
            Decimal("0.00"),
        )

    return render(
        request,
        "orders/management.html",
        {
            "orders": orders,
            "statuses": Order.order_status_choices,
            "selected_status": selected_status,
            "query": query,
        },
    )

@login_required
@require_POST
def update_order_status(request, order_id):

    if not request.user.is_staff:
        raise PermissionDenied

    try:

        OrderStatusService.change_status(
            request.user,
            order_id,
            request.POST.get("status", ""),
        )

        messages.success(
            request,
            "Order status updated. Customer notified.",
        )

    except (ValueError, Order.DoesNotExist) as error:

        messages.error(request, str(error))

    return redirect("manage-orders")
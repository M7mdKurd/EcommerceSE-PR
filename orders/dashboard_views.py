from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.utils import timezone

from orders.models import Order
from orders.sales_service import SalesService
from products.stock_alert_service import StockAlertService


@login_required
def sales_dashboard(request):

    if not request.user.is_staff:
        raise PermissionDenied

    today = timezone.localdate()

    daily_sales = SalesService.get_daily_sales(today)
    weekly_sales = SalesService.get_weekly_sales()
    stock_summary = StockAlertService.get_summary()

    recent_orders = Order.objects.select_related(
        "user"
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at")[:5]

    for order in recent_orders:

        order.display_total = sum(
            (item.item_total for item in order.items.all()),
            Decimal("0.00"),
        )

    return render(
        request,
        "orders/dashboard.html",
        {
            "today": today,
            "sales": daily_sales,
            "weekly_sales": weekly_sales,
            "recent_orders": recent_orders,
            "stock_summary": stock_summary,
        },
    )

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from products.stock_alert_service import StockAlertService


@login_required
def stock_alerts(request):

    if not request.user.is_staff:
        raise PermissionDenied

    products = StockAlertService.get_low_stock_products()
    summary = StockAlertService.get_summary()

    return render(
        request,
        "storefront/stock_alerts.html",
        {
            "products": products,
            "summary": summary,
            "threshold": StockAlertService.THRESHOLD,
        },
    )
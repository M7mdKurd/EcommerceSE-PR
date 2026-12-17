from django.urls import path

from orders import storefront_views
from orders import dashboard_views


urlpatterns = [
    path(
        "orders/",
        storefront_views.order_history,
        name="storefront-orders",
    ),
    path(
    "management/dashboard/",
    dashboard_views.sales_dashboard,
    name="sales-dashboard",
),
]
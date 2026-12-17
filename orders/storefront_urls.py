from django.urls import path

from orders import storefront_views
from orders import dashboard_views
from orders import checkout_views
from orders import management_views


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

    path(
        "checkout/",
        checkout_views.checkout,
        name="storefront-checkout",
    ),

    path(
        "checkout/confirmation/<int:order_id>/",
        checkout_views.confirmation,
        name="storefront-confirmation",
    ),
    path(
    "management/orders/",
    management_views.manage_orders,
    name="manage-orders",
),
    path(
        "management/orders/<int:order_id>/status/",
        management_views.update_order_status,
        name="update-order-status",
    ),

]
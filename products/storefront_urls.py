from django.urls import path

from products.storefront_views import home
from products import inventory_views
from products import stock_alert_views


urlpatterns = [

    path(
        "",
        home,
        name="storefront-home",
    ),

    path(
        "management/inventory/",
        inventory_views.inventory,
        name="manage-inventory",
    ),

    path(
        "management/inventory/<int:product_id>/stock/",
        inventory_views.update_stock,
        name="update-stock",
    ),

    path(
        "management/stock-alerts/",
        stock_alert_views.stock_alerts,
        name="stock-alerts",
    ),

]
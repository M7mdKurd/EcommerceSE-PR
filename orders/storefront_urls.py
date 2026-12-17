from django.urls import path

from orders import storefront_views


urlpatterns = [
    path(
        "orders/",
        storefront_views.order_history,
        name="storefront-orders",
    ),
]
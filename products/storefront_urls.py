from django.urls import path

from products.storefront_views import home

urlpatterns = [
    path("", home, name="storefront-home"),
]
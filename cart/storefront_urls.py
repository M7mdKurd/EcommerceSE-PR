from django.urls import path

from cart import storefront_views

urlpatterns = [
    path("bag/", storefront_views.bag,
         name="storefront-cart"),

    path("bag/add/<int:product_id>/",
         storefront_views.add_to_bag,
         name="storefront-add-to-bag"),

    path("bag/update/<int:item_id>/",
         storefront_views.update_bag,
         name="storefront-update-bag"),

    path("bag/remove/<int:item_id>/",
         storefront_views.remove_from_bag,
         name="storefront-remove-from-bag"),
]
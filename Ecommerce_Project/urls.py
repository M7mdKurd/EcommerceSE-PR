from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from Ecommerce_Project import settings

urlpatterns = [
    path("", include("products.storefront_urls")),
    path("admin/", admin.site.urls),
    path("api/", include("products.urls")),
    path("api/", include("cart.urls")),
    path("api/", include("orders.urls")),
    path("api/", include("auth.urls")),
    path("", include("cart.storefront_urls")),
    path("", include("orders.storefront_urls")),
    path("", include("users.storefront_urls")),
    
]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
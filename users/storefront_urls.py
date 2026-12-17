from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from users import storefront_views


urlpatterns = [

    path(
        "account/login/",
        LoginView.as_view(
            template_name="users/login.html",
        ),
        name="storefront-login",
    ),

    path(
        "account/register/",
        storefront_views.register,
        name="storefront-register",
    ),

    path(
        "account/logout/",
        LogoutView.as_view(),
        name="storefront-logout",
    ),

]
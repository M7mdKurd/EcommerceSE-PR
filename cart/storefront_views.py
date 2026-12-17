from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from cart.models import Cart, CartItem
from cart.services import CartService
from products.models import Products
from django.contrib.auth.views import redirect_to_login
from django.urls import reverse


@login_required(login_url="/account/login/")
def bag(request):
    cart, _ = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.select_related("product")

    return render(
        request,
        "cart/bag.html",
        {
            "items": items,
            "total": CartService.get_total(cart),
        },
    )


@login_required(login_url="/account/login/")
@require_POST
def add_to_bag(request, product_id):

    if not request.user.is_authenticated:
        return redirect_to_login(
            reverse("storefront-home")
        )
    try:
        CartService.add_item(
            request.user,
            product_id,
        )
        messages.success(request, "Product added to your bag.")

    except (ValueError, Products.DoesNotExist) as error:
        messages.error(request, str(error))

    return redirect("storefront-cart")


@login_required(login_url="/account/login/")
@require_POST
def update_bag(request, item_id):
    try:
        quantity = int(request.POST.get("quantity", "1"))

        CartService.update_quantity(
            request.user,
            item_id,
            quantity,
        )

        messages.success(request, "Quantity updated.")

    except (ValueError, CartItem.DoesNotExist) as error:
        messages.error(request, str(error))

    return redirect("storefront-cart")


@login_required(login_url="/account/login/")
@require_POST
def remove_from_bag(request, item_id):
    CartService.remove_item(request.user, item_id)

    messages.success(request, "Product removed.")

    return redirect("storefront-cart")
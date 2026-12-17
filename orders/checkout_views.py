from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from cart.models import Cart
from cart.services import CartService
from orders.checkout_service import CheckoutService
from orders.forms import CheckoutForm
from orders.models import Order


@login_required
def checkout(request):

    cart = Cart.objects.filter(user=request.user).first()

    if not cart or not cart.items.exists():

        messages.error(
            request,
            "Your shopping bag is empty.",
        )

        return redirect("storefront-cart")

    if request.method == "POST":

        form = CheckoutForm(request.POST)

        if form.is_valid():

            try:
                order = CheckoutService.place_order(
                    request.user,
                    form.get_shipping_address(),
                    form.cleaned_data["payment_code"],
                )

                return redirect(
                    "storefront-confirmation",
                    order_id=order.id,
                )

            except ValueError as error:
                form.add_error(None, str(error))

    else:
        form = CheckoutForm()

    return render(
        request,
        "orders/checkout.html",
        {
            "form": form,
            "items": cart.items.select_related("product"),
            "total": CartService.get_total(cart),
        },
    )


@login_required
def confirmation(request, order_id):

    order = get_object_or_404(
        Order,
        pk=order_id,
        user=request.user,
    )

    total = sum(
        item.item_total for item in order.items.all()
    )

    return render(
        request,
        "orders/confirmation.html",
        {
            "order": order,
            "total": total,
        },
    )
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from products.models import Products
from products.inventory_service import InventoryService


@login_required
def inventory(request):

    if not request.user.is_staff:
        raise PermissionDenied

    query = request.GET.get("q", "").strip()

    all_products = Products.objects.all()

    products = all_products.select_related(
        "category"
    ).order_by("name")

    if query:

        products = products.filter(
            Q(name__icontains=query)
            | Q(category__name__icontains=query)
        )

    return render(
        request,
        "storefront/inventory.html",
        {
            "products": products,
            "query": query,
            "total_products": all_products.count(),
            "in_stock": all_products.filter(
                stock__gt=0
            ).count(),
            "out_of_stock": all_products.filter(
                stock=0
            ).count(),
        },
    )


@login_required
@require_POST
def update_stock(request, product_id):

    if not request.user.is_staff:
        raise PermissionDenied

    try:

        quantity = int(request.POST.get("stock", ""))

        product = InventoryService.update_stock(
            request.user,
            product_id,
            quantity,
        )

        messages.success(
            request,
            f"{product.name}: stock updated to {quantity}.",
        )

    except ValueError:

        messages.error(
            request,
            "Enter a valid non-negative stock quantity.",
        )

    except Products.DoesNotExist:

        messages.error(
            request,
            "Product not found.",
        )

    return redirect("manage-inventory")
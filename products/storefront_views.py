from django.db.models import Q
from django.shortcuts import render

from products.models import Products


def home(request):
    query = request.GET.get("q", "").strip()

    products = Products.objects.filter(
        status=True
    ).select_related("category").order_by("name")

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
        )

    return render(
        request,
        "storefront/home.html",
        {
            "products": products,
            "query": query,
        },
    )
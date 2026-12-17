from django.db.models import Sum

from cart.models import CartItem


def bag_counter(request):
    if not request.user.is_authenticated:
        return {"bag_count": 0}

    count = CartItem.objects.filter(
        cart__user=request.user
    ).aggregate(total=Sum("quantity"))["total"]

    return {"bag_count": count or 0}
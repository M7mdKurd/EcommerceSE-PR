from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from orders.models import Order


class SalesService:

    @staticmethod
    def get_daily_sales(day):

        orders = Order.objects.filter(
            created_at__date=day
        ).exclude(
            order_status="cancelled"
        ).prefetch_related("items__product")

        revenue = Decimal("0.00")
        items_sold = 0

        for order in orders:
            for item in order.items.all():
                revenue += item.item_total
                items_sold += item.quantity

        return {
            "revenue": revenue,
            "order_count": len(orders),
            "items_sold": items_sold,
        }

    @classmethod
    def get_weekly_sales(cls):

        today = timezone.localdate()
        days = []

        for offset in range(6, -1, -1):

            day = today - timedelta(days=offset)
            sales = cls.get_daily_sales(day)

            days.append({
                "day": day.strftime("%a"),
                "revenue": sales["revenue"],
            })

        maximum = max(
            (day["revenue"] for day in days),
            default=Decimal("0.00"),
        )

        for day in days:
            day["height"] = (
                float(day["revenue"] / maximum * 100)
                if maximum > 0 else 0
            )

        return days
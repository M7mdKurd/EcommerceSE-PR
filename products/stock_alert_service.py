from products.models import Products


class StockAlertService:

    THRESHOLD = 5

    @classmethod
    def get_low_stock_products(cls):

        return Products.objects.filter(
            stock__lt=cls.THRESHOLD
        ).select_related(
            "category"
        ).order_by("stock", "name")

    @classmethod
    def get_summary(cls):

        products = Products.objects.all()

        return {
            "low_stock_count": products.filter(
                stock__lt=cls.THRESHOLD
            ).count(),

            "out_of_stock_count": products.filter(
                stock=0
            ).count(),

            "healthy_stock_count": products.filter(
                stock__gte=cls.THRESHOLD
            ).count(),
        }
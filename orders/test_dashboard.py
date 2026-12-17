from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from orders.models import Order, OrderItem
from orders.sales_service import SalesService
from products.models import Category, Products


class SalesDashboardTests(TestCase):

    def setUp(self):

        self.manager = User.objects.create_user(
            username="manager",
            password="test12345",
            is_staff=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
            password="test12345",
        )

        self.product = Products.objects.create(
            name="Laptop",
            price=Decimal("500.00"),
            stock=10,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

        self.today = timezone.localdate()
        self.url = reverse("sales-dashboard")

    def create_order(self, quantity=1, status="pending"):

        order = Order.objects.create(
            user=self.customer,
            delivery_address="Erbil",
            order_status=status,
        )

        OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=quantity,
        )

        return order

    def test_manager_can_access_dashboard(self):

        self.client.force_login(self.manager)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_customer_cannot_access_dashboard(self):

        self.client.force_login(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_guest_cannot_access_dashboard(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_empty_sales(self):

        sales = SalesService.get_daily_sales(self.today)

        self.assertEqual(sales["revenue"], Decimal("0.00"))
        self.assertEqual(sales["order_count"], 0)
        self.assertEqual(sales["items_sold"], 0)

    def test_daily_revenue(self):

        self.create_order(quantity=2)
        self.create_order(quantity=3)

        sales = SalesService.get_daily_sales(self.today)

        self.assertEqual(
            sales["revenue"], Decimal("2500.00")
        )

        self.assertEqual(sales["order_count"], 2)
        self.assertEqual(sales["items_sold"], 5)

    def test_cancelled_orders_excluded(self):

        self.create_order(quantity=2, status="cancelled")

        sales = SalesService.get_daily_sales(self.today)

        self.assertEqual(sales["revenue"], Decimal("0.00"))
        self.assertEqual(sales["order_count"], 0)

    def test_previous_day_excluded(self):

        order = self.create_order(quantity=2)

        Order.objects.filter(id=order.id).update(
            created_at=timezone.now() - timedelta(days=1)
        )

        sales = SalesService.get_daily_sales(self.today)

        self.assertEqual(sales["order_count"], 0)

    def test_weekly_chart(self):

        self.create_order(quantity=2)

        days = SalesService.get_weekly_sales()

        self.assertEqual(len(days), 7)
        self.assertEqual(days[-1]["revenue"], Decimal("1000.00"))
        self.assertEqual(days[-1]["height"], 100)

    def test_revenue_quantity_boundaries(self):

        for quantity in [1, 5, 10]:

            with self.subTest(quantity=quantity):

                Order.objects.all().delete()

                self.create_order(quantity=quantity)

                sales = SalesService.get_daily_sales(
                    self.today
                )

                self.assertEqual(
                    sales["revenue"],
                    Decimal("500.00") * quantity,
                )
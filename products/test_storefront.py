from django.test import TestCase
from django.urls import reverse

from products.models import Category, Products


class StorefrontSearchTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Electronics"
        )

        Products.objects.create(
            name="Apple MacBook",
            description="Premium laptop",
            price=999,
            stock=10,
            category=self.category,
        )

        Products.objects.create(
            name="Wireless Headphones",
            description="High quality audio",
            price=149,
            stock=0,
            category=self.category,
        )

        self.url = reverse("storefront-home")

    def test_homepage_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Apple MacBook")

    def test_search_matching_product(self):
        response = self.client.get(
            self.url, {"q": "MacBook"}
        )

        self.assertContains(response, "Apple MacBook")
        self.assertNotContains(response, "Wireless Headphones")

    def test_search_case_insensitive(self):
        response = self.client.get(
            self.url, {"q": "macbook"}
        )

        self.assertContains(response, "Apple MacBook")

    def test_search_no_results(self):
        response = self.client.get(
            self.url, {"q": "NonexistentProduct"}
        )

        self.assertContains(response, "No products found.")

    def test_search_by_description(self):
        response = self.client.get(
            self.url, {"q": "audio"}
        )

        self.assertContains(response, "Wireless Headphones")
        self.assertNotContains(response, "Apple MacBook")
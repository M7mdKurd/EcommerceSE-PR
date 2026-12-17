from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from cart.models import CartItem
from products.models import Category, Products


class CartAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="customer",
            password="test12345",
        )

        self.client.force_authenticate(user=self.user)

        self.product = Products.objects.create(
            name="Laptop",
            description="Test laptop",
            price=500,
            stock=5,
            category=Category.objects.create(
                name="Electronics"
            ),
        )

    def test_api_add_product(self):
        response = self.client.post(
            "/api/cart/add/",
            {
                "product_id": self.product.id,
                "quantity": 1,
            },
        )

        self.assertEqual(response.status_code, 201)

    def test_api_increment_quantity(self):
        data = {
            "product_id": self.product.id,
            "quantity": 1,
        }

        self.client.post("/api/cart/add/", data)
        response = self.client.post("/api/cart/add/", data)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["quantity"], 2)

    def test_api_invalid_quantity(self):
        response = self.client.post(
            "/api/cart/add/",
            {
                "product_id": self.product.id,
                "quantity": -1,
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_api_remove_item(self):
        response = self.client.post(
            "/api/cart/add/",
            {
                "product_id": self.product.id,
                "quantity": 1,
            },
        )

        item_id = response.data["id"]

        response = self.client.delete(
            f"/api/cart/{item_id}/items/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            CartItem.objects.filter(id=item_id).exists()
        )

    def test_api_unauthenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 401)
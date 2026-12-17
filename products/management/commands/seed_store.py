import json
from decimal import Decimal
from urllib.request import urlopen, Request
from urllib.parse import urlsplit
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError

from products.models import Category, Products


PRODUCTS_PER_CATEGORY = 4


class Command(BaseCommand):
    help = "Populate the store with sample electronics"

    def download(self, url):
        request = Request(
            url,
            headers={"User-Agent": "37Vibes-Demo/1.0"},
        )

        with urlopen(request, timeout=20) as response:
            return response.read()

    def handle(self, *args, **options):

        categories = {
            "laptops": "Laptops",
            "smartphones": "Smartphones",
            "mobile-accessories": "Accessories",
        }

        for slug, name in categories.items():

            url = (
                "https://dummyjson.com/products/category/"
                + slug
            )

            try:
                data = json.loads(self.download(url))
            except (OSError, ValueError) as error:
                raise CommandError(
                    f"Unable to retrieve products: {error}"
                ) from error

            category, _ = Category.objects.get_or_create(
                name=name,
                defaults={
                    "description": f"Explore our {name.lower()}."
                },
            )

            items = data["products"][:PRODUCTS_PER_CATEGORY]

            for index, item in enumerate(items):

                stock = item["stock"]

                # Include stock boundary cases for testing.
                if slug == "mobile-accessories":
                    if index == 0:
                        stock = 0
                    elif index == 1:
                        stock = 3

                product, created = Products.objects.get_or_create(
                    name=item["title"],
                    category=category,
                    defaults={
                        "description": item["description"],
                        "price": Decimal(str(item["price"])),
                        "stock": stock,
                        "status": True,
                    },
                )

                if not product.image or not product.image.storage.exists(
                    product.image.name
                ):
                    try:
                        image_url = item["thumbnail"]
                        image_data = self.download(image_url)

                        extension = Path(
                            urlsplit(image_url).path
                        ).suffix or ".webp"

                        product.image.save(
                            f"demo-{item['id']}{extension}",
                            ContentFile(image_data),
                            save=True,
                        )

                    except OSError as error:
                        self.stdout.write(
                            self.style.WARNING(
                                f"Image unavailable: {error}"
                            )
                        )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Ready: {product.name}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS("Store catalogue is ready.")
        )
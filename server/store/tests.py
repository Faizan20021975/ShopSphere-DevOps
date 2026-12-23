
from django.core.management import call_command
from django.test import TestCase

from .models import Category, Product


class SeedCatalogTests(TestCase):
    def test_seed_creates_catalog_and_can_be_repeated(self):
        call_command("seed", verbosity=0)

        self.assertEqual(Category.objects.count(), 9)
        self.assertEqual(Product.objects.count(), 36)
        self.assertEqual(
            [category.products.count() for category in Category.objects.order_by("name")],
            [4] * 9,
        )

        # Verify product image URLs without checking frontend files
        image_urls = [
            product.image_url for product in Product.objects.all()
        ]

        self.assertEqual(len(image_urls), 36)
        self.assertTrue(
            all(url.startswith("/products/") for url in image_urls)
        )

        product = Product.objects.get(name="Noise-Cancelling Headphones")
        product.stock = 0
        product.image_url = "https://example.com/old-image.jpg"
        product.save()

        call_command("seed", verbosity=0)

        product.refresh_from_db()
        self.assertEqual(Product.objects.count(), 36)
        self.assertEqual(product.stock, 0)
        self.assertEqual(
            product.image_url,
            "/products/electronics-headphones.jpg",
        )

    def test_product_list_includes_all_products_and_category_filter(self):
        call_command("seed", verbosity=0)

        all_products = self.client.get("/api/products/")
        electronics = self.client.get("/api/products/?category=electronics")

        self.assertEqual(all_products.status_code, 200)
        self.assertEqual(len(all_products.data), 36)
        self.assertEqual(electronics.status_code, 200)
        self.assertEqual(len(electronics.data), 4)


from django.contrib.auth.models import User
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APITestCase
from .models import Category, Product, Review, WishlistItem


class StoreTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="shopper", email="shopper@example.com", password="StrongPass123")
        self.other_user = User.objects.create_user(username="reviewer", email="reviewer@example.com", password="StrongPass123")
        self.staff = User.objects.create_user(username="staff", email="staff@example.com", password="StrongPass123", is_staff=True)
        self.category = Category.objects.create(name="Electronics")
        self.active_product = Product.objects.create(
            category=self.category,
            name="Active Item",
            description="Visible to all",
            price=1000,
            stock=10,
            is_active=True,
        )
        self.inactive_product = Product.objects.create(
            category=self.category,
            name="Hidden Item",
            description="Staff only",
            price=2000,
            stock=5,
            is_active=False,
        )

    def test_duplicate_wishlist_request_returns_200_without_error(self):
        self.client.force_authenticate(self.user)
        first = self.client.post("/api/wishlist/", {"product_id": self.active_product.id}, format="json")
        self.assertEqual(first.status_code, 201)

        second = self.client.post("/api/wishlist/", {"product_id": self.active_product.id}, format="json")
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.data["id"], first.data["id"])
        self.assertEqual(WishlistItem.objects.filter(user=self.user, product=self.active_product).count(), 1)

    def test_wishlist_delete_and_inactive_product_rejected(self):
        self.client.force_authenticate(self.user)
        self.client.post("/api/wishlist/", {"product_id": self.active_product.id}, format="json")
        delete_res = self.client.delete(f"/api/wishlist/{self.active_product.id}/")
        self.assertEqual(delete_res.status_code, 204)
        self.assertEqual(WishlistItem.objects.count(), 0)

        inactive_res = self.client.post("/api/wishlist/", {"product_id": self.inactive_product.id}, format="json")
        self.assertEqual(inactive_res.status_code, 400)

    def test_inactive_product_hidden_from_anonymous_and_customers(self):
        # Anonymous user
        self.assertEqual(self.client.get(f"/api/products/{self.inactive_product.id}/").status_code, 404)
        list_anon = self.client.get("/api/products/")
        self.assertEqual(list_anon.status_code, 200)
        self.assertEqual([p["id"] for p in list_anon.data["results"]], [self.active_product.id])

        # Authenticated non-staff customer
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get(f"/api/products/{self.inactive_product.id}/").status_code, 404)
        self.assertEqual(self.client.get(f"/api/products/{self.active_product.id}/").status_code, 200)
        list_user = self.client.get("/api/products/")
        self.assertEqual([p["id"] for p in list_user.data["results"]], [self.active_product.id])

    def test_inactive_product_accessible_to_staff(self):
        self.client.force_authenticate(self.staff)
        detail = self.client.get(f"/api/products/{self.inactive_product.id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["name"], "Hidden Item")

        listing = self.client.get("/api/products/")
        self.assertEqual(listing.status_code, 200)
        ids = {p["id"] for p in listing.data["results"]}
        self.assertIn(self.inactive_product.id, ids)
        self.assertIn(self.active_product.id, ids)

    def test_product_list_annotations_avoid_n_plus_one(self):
        for i in range(6):
            p = Product.objects.create(
                category=self.category,
                name=f"Product {i}",
                description="Desc",
                price=100 + i,
                stock=5,
            )
            Review.objects.create(product=p, user=self.user, rating=4, comment="Good")
            Review.objects.create(product=p, user=self.other_user, rating=5, comment="Great")

        with CaptureQueriesContext(connection) as ctx:
            res = self.client.get("/api/products/")

        self.assertEqual(res.status_code, 200)
        results = res.data["results"]
        self.assertEqual(len(results), 7)
        rated = next(item for item in results if item["name"] == "Product 0")
        self.assertEqual(rated["average_rating"], 4.5)
        self.assertEqual(rated["review_count"], 2)
        # Constant query count: pagination count + annotated product query
        self.assertLessEqual(len(ctx), 3)

    def test_wishlist_list_annotations_avoid_n_plus_one(self):
        self.client.force_authenticate(self.user)
        for i in range(4):
            p = Product.objects.create(
                category=self.category,
                name=f"Saved {i}",
                description="Desc",
                price=200 + i,
                stock=3,
            )
            Review.objects.create(product=p, user=self.other_user, rating=5, comment="Nice")
            WishlistItem.objects.create(user=self.user, product=p)

        with CaptureQueriesContext(connection) as ctx:
            res = self.client.get("/api/wishlist/")

        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 4)
        self.assertEqual(res.data[0]["product"]["average_rating"], 5.0)
        self.assertEqual(res.data[0]["product"]["review_count"], 1)
        self.assertLessEqual(len(ctx), 3)

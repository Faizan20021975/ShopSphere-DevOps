from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from store.models import Category, Product
from .models import Address, Order

class CommerceFlowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="buyer", email="buyer@example.com", password="StrongPass123")
        self.category = Category.objects.create(name="Test")
        self.product = Product.objects.create(category=self.category, name="Test Product", description="Test", price=500, stock=5)
        self.address = Address.objects.create(user=self.user, full_name="Buyer", phone="9999999999", line1="Main Road", city="Vizag", state="Andhra Pradesh", postal_code="530001")
        self.client.force_authenticate(self.user)

    def test_complete_checkout_flow(self):
        cart_response = self.client.post("/api/cart/", {"product_id": self.product.id, "quantity": 2}, format="json")
        self.assertEqual(cart_response.status_code, 201)
        checkout_response = self.client.post("/api/checkout/", {"address_id": self.address.id, "payment_method": "cod"}, format="json")
        self.assertEqual(checkout_response.status_code, 201)
        self.assertEqual(Order.objects.count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_regular_user_cannot_create_product(self):
        response = self.client.post("/api/products/", {"category": self.category.id, "name": "Forbidden", "description": "No", "price": 100, "stock": 1}, format="json")
        self.assertEqual(response.status_code, 403)

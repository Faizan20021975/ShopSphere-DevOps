from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from store.models import Category, Product
from .models import Address, Order


class CommerceFlowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="buyer", email="buyer@example.com", password="StrongPass123")
        self.admin = User.objects.create_user(username="admin", email="admin@example.com", password="StrongPass123", is_staff=True)
        self.category = Category.objects.create(name="Test")
        self.product = Product.objects.create(category=self.category, name="Test Product", description="Test", price=500, stock=5)
        self.address = Address.objects.create(user=self.user, full_name="Buyer", phone="9999999999", line1="Main Road", city="Vizag", state="Andhra Pradesh", postal_code="530001")
        self.client.force_authenticate(self.user)

    def _place_order(self, quantity=2):
        cart_response = self.client.post("/api/cart/", {"product_id": self.product.id, "quantity": quantity}, format="json")
        self.assertEqual(cart_response.status_code, 201)
        checkout_response = self.client.post("/api/checkout/", {"address_id": self.address.id, "payment_method": "cod"}, format="json")
        self.assertEqual(checkout_response.status_code, 201)
        return checkout_response.data["id"]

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

    def test_customer_cancellation_restores_stock_once(self):
        order_id = self._place_order(quantity=2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

        first = self.client.patch(f"/api/orders/{order_id}/cancel/")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.data["status"], "cancelled")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

        second = self.client.patch(f"/api/orders/{order_id}/cancel/")
        self.assertEqual(second.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_admin_cancellation_restores_stock_once(self):
        order_id = self._place_order(quantity=3)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2)

        self.client.force_authenticate(self.admin)
        first = self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "cancelled"}, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.data["status"], "cancelled")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

        # Repeated admin cancellation must fail and not double-restore stock
        second = self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "cancelled"}, format="json")
        self.assertEqual(second.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

        # Cancelled order must not transition back to placed or confirmed
        for target in ("placed", "confirmed", "shipped", "out_for_delivery", "delivered"):
            res = self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": target}, format="json")
            self.assertEqual(res.status_code, 400)

        # Customer cancellation after admin cancellation must also fail with stock unchanged
        self.client.force_authenticate(self.user)
        cust = self.client.patch(f"/api/orders/{order_id}/cancel/")
        self.assertEqual(cust.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

    def test_customer_cancellation_after_admin_shipped_rejected(self):
        order_id = self._place_order(quantity=1)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "confirmed"}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "shipped"}, format="json").status_code, 200)

        # Admin cannot cancel shipped order
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "cancelled"}, format="json").status_code, 400)

        # Customer cannot cancel shipped order
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.patch(f"/api/orders/{order_id}/cancel/").status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)

    def test_invalid_status_transitions_rejected(self):
        order_id = self._place_order(quantity=1)
        self.client.force_authenticate(self.admin)

        # Same status and skipped statuses rejected
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "placed"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "shipped"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "delivered"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "bogus"}, format="json").status_code, 400)

    def test_delivered_order_cannot_be_cancelled_or_updated(self):
        order_id = self._place_order(quantity=2)
        self.client.force_authenticate(self.admin)

        for next_status in ("confirmed", "shipped", "out_for_delivery", "delivered"):
            res = self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": next_status}, format="json")
            self.assertEqual(res.status_code, 200)

        order = Order.objects.get(pk=order_id)
        self.assertEqual(order.payment_status, "paid")

        # Admin cannot cancel or revert delivered order
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "cancelled"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "placed"}, format="json").status_code, 400)

        # Customer cannot cancel delivered order
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.patch(f"/api/orders/{order_id}/cancel/").status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_regular_user_cannot_access_admin_order_status(self):
        order_id = self._place_order(quantity=1)
        response = self.client.patch(f"/api/admin/orders/{order_id}/status/", {"status": "confirmed"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_checkout_rejects_other_users_address(self):
        other = User.objects.create_user(username="other", email="other@example.com", password="StrongPass123")
        other_address = Address.objects.create(user=other, full_name="Other", phone="8888888888", line1="Side St", city="Lahore", state="Punjab", postal_code="54000")
        self.client.post("/api/cart/", {"product_id": self.product.id, "quantity": 1}, format="json")
        response = self.client.post("/api/checkout/", {"address_id": other_address.id, "payment_method": "cod"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

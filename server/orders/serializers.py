from rest_framework import serializers
from store.models import Product
from store.serializers import ProductSerializer
from .models import Address, CartItem, Order, OrderItem

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ["id", "full_name", "phone", "line1", "line2", "city", "state", "postal_code", "is_default"]

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(source="product", queryset=Product.objects.filter(is_active=True), write_only=True)
    subtotal = serializers.SerializerMethodField()
    class Meta:
        model = CartItem
        fields = ["id", "product", "product_id", "quantity", "subtotal"]
    def get_subtotal(self, obj):
        return obj.product.price * obj.quantity
    def validate(self, attrs):
        product = attrs.get("product") or self.instance.product
        quantity = attrs.get("quantity", self.instance.quantity if self.instance else 1)
        if quantity < 1 or quantity > product.stock:
            raise serializers.ValidationError(f"Choose between 1 and {product.stock} item(s).")
        return attrs

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "price", "quantity"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    address = AddressSerializer(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    customer_name = serializers.CharField(source="user.username", read_only=True)
    class Meta:
        model = Order
        fields = ["id", "customer_name", "address", "items", "total_amount", "status", "status_display", "payment_method", "payment_status", "created_at", "updated_at"]

class CheckoutSerializer(serializers.Serializer):
    address_id = serializers.PrimaryKeyRelatedField(source="address", queryset=Address.objects.all())
    payment_method = serializers.ChoiceField(choices=["cod"], default="cod")
    def validate_address_id(self, address):
        if address.user != self.context["request"].user:
            raise serializers.ValidationError("Invalid address.")
        return address

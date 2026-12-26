from decimal import Decimal
from django.db import models, transaction
from django.db.models import Sum
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from store.models import Product
from .models import Address, CartItem, Order, OrderItem
from .serializers import AddressSerializer, CartItemSerializer, CheckoutSerializer, OrderSerializer


def restore_order_stock(order):
    items = list(order.items.order_by("product_id"))
    product_ids = sorted({item.product_id for item in items})
    if product_ids:
        list(Product.objects.select_for_update().filter(id__in=product_ids).order_by("id"))
    for item in items:
        Product.objects.filter(pk=item.product_id).update(stock=models.F("stock") + item.quantity)

class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)

class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    pagination_class = None
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)
    def perform_create(self, serializer):
        if serializer.validated_data.get("is_default"):
            Address.objects.filter(user=self.request.user).update(is_default=False)
        serializer.save(user=self.request.user)

class CartListCreateView(generics.ListCreateAPIView):
    serializer_class = CartItemSerializer
    pagination_class = None
    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user).select_related("product", "product__category")
    @transaction.atomic
    def perform_create(self, serializer):
        product = Product.objects.select_for_update().get(pk=serializer.validated_data["product"].pk)
        quantity = serializer.validated_data.get("quantity", 1)
        existing = CartItem.objects.select_for_update().filter(user=self.request.user, product=product).first()
        if existing:
            new_quantity = existing.quantity + quantity
            if new_quantity > product.stock:
                raise ValidationError(f"Only {product.stock} item(s) available.")
            existing.quantity = new_quantity
            existing.save(update_fields=["quantity", "updated_at"])
            serializer.instance = existing
        else:
            if quantity > product.stock:
                raise ValidationError(f"Only {product.stock} item(s) available.")
            serializer.save(user=self.request.user)

class CartItemView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CartItemSerializer
    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user)

class CheckoutView(APIView):
    @transaction.atomic
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        cart = list(CartItem.objects.filter(user=request.user).select_related("product"))
        if not cart:
            return Response({"detail": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
        product_ids = sorted({i.product_id for i in cart})
        products = {p.id: p for p in Product.objects.select_for_update().filter(id__in=product_ids).order_by("id")}
        total = Decimal("0.00")
        for item in cart:
            product = products[item.product_id]
            if not product.is_active or item.quantity > product.stock:
                return Response({"detail": f"Insufficient stock for {product.name}."}, status=status.HTTP_400_BAD_REQUEST)
            total += product.price * item.quantity
        order = Order.objects.create(user=request.user, address=serializer.validated_data["address"], total_amount=total, payment_method="cod")
        rows = []
        for item in cart:
            product = products[item.product_id]
            rows.append(OrderItem(order=order, product=product, product_name=product.name, price=product.price, quantity=item.quantity))
            product.stock -= item.quantity
            product.save(update_fields=["stock"])
        OrderItem.objects.bulk_create(rows)
        CartItem.objects.filter(user=request.user).delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

class MyOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related("address", "user").prefetch_related("items")

class MyOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related("address", "user").prefetch_related("items")

class CancelOrderView(APIView):
    @transaction.atomic
    def patch(self, request, pk):
        order = generics.get_object_or_404(Order.objects.select_for_update(), pk=pk, user=request.user)
        if order.status == "cancelled":
            return Response({"detail": "This order is already cancelled."}, status=status.HTTP_400_BAD_REQUEST)
        if order.status == "delivered":
            return Response({"detail": "Delivered orders cannot be cancelled."}, status=status.HTTP_400_BAD_REQUEST)
        if order.status not in Order.CANCELLABLE_STATUSES:
            return Response({"detail": "This order can no longer be cancelled."}, status=status.HTTP_400_BAD_REQUEST)
        restore_order_stock(order)
        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)

class AdminOrderListView(generics.ListAPIView):
    queryset = Order.objects.select_related("address", "user").prefetch_related("items")
    serializer_class = OrderSerializer
    permission_classes = [IsAdmin]

class AdminOrderStatusView(APIView):
    permission_classes = [IsAdmin]
    @transaction.atomic
    def patch(self, request, pk):
        order = generics.get_object_or_404(Order.objects.select_for_update(), pk=pk)
        value = request.data.get("status")
        if value not in dict(Order.STATUS_CHOICES):
            return Response({"detail": "Invalid order status."}, status=status.HTTP_400_BAD_REQUEST)
        if order.status == "cancelled":
            return Response({"detail": "Cancelled orders cannot be updated."}, status=status.HTTP_400_BAD_REQUEST)
        if order.status == "delivered":
            return Response({"detail": "Delivered orders cannot be updated."}, status=status.HTTP_400_BAD_REQUEST)
        if value == order.status:
            return Response({"detail": "Order is already in this status."}, status=status.HTTP_400_BAD_REQUEST)
        allowed = Order.ALLOWED_STATUS_TRANSITIONS.get(order.status, set())
        if value not in allowed:
            return Response(
                {"detail": f"Cannot transition order from '{order.status}' to '{value}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if value == "cancelled":
            restore_order_stock(order)
        order.status = value
        update_fields = ["status", "updated_at"]
        if value == "delivered" and order.payment_method == "cod":
            order.payment_status = "paid"
            update_fields.append("payment_status")
        order.save(update_fields=update_fields)
        return Response(OrderSerializer(order).data)

class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]
    def get(self, request):
        active = Order.objects.exclude(status="cancelled")
        return Response({"orders": Order.objects.count(), "customers": Order.objects.values("user").distinct().count(), "revenue": active.aggregate(value=Sum("total_amount"))["value"] or 0, "low_stock": Product.objects.filter(is_active=True, stock__lte=5).count()})

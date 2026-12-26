from django.db import IntegrityError
from django.db.models import Avg, Count, Q
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Category, Product, Review, WishlistItem
from .permissions import IsAdminOrReadOnly
from .serializers import CategorySerializer, ProductDetailSerializer, ProductSerializer, ReviewSerializer, WishlistSerializer

class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None

class ProductListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    def get_queryset(self):
        queryset = Product.objects.select_related("category").annotate(
            _average_rating=Avg("reviews__rating"),
            _review_count=Count("reviews", distinct=True),
        )
        if not (self.request.user.is_authenticated and self.request.user.is_staff):
            queryset = queryset.filter(is_active=True)
        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        ordering = self.request.query_params.get("ordering")
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))
        if category:
            queryset = queryset.filter(category__slug=category)
        if ordering in {"price", "-price", "name", "-created_at"}:
            queryset = queryset.order_by(ordering, "-id")
        else:
            queryset = queryset.order_by("-created_at", "-id")
        return queryset

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = [IsAdminOrReadOnly]
    def get_queryset(self):
        queryset = Product.objects.select_related("category").prefetch_related("reviews__user").annotate(
            _average_rating=Avg("reviews__rating"),
            _review_count=Count("reviews", distinct=True),
        )
        if not (self.request.user.is_authenticated and self.request.user.is_staff):
            queryset = queryset.filter(is_active=True)
        return queryset

class ProductReviewView(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    def create(self, request, *args, **kwargs):
        product = generics.get_object_or_404(Product, pk=self.kwargs["pk"], is_active=True)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review, created = Review.objects.update_or_create(
            user=request.user,
            product=product,
            defaults=serializer.validated_data,
        )
        return Response(self.get_serializer(review).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class WishlistView(generics.ListCreateAPIView):
    serializer_class = WishlistSerializer
    pagination_class = None
    def get_queryset(self):
        return (
            WishlistItem.objects.filter(user=self.request.user)
            .select_related("product", "product__category")
            .annotate(
                _product_average_rating=Avg("product__reviews__rating"),
                _product_review_count=Count("product__reviews", distinct=True),
            )
        )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data["product"]
        try:
            item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
        except IntegrityError:
            item = WishlistItem.objects.filter(user=request.user, product=product).first()
            if item is None:
                raise
            created = False
        output = self.get_serializer(item)
        return Response(output.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class WishlistDeleteView(APIView):
    def delete(self, request, product_id):
        WishlistItem.objects.filter(user=request.user, product_id=product_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

from django.db.models import Avg
from rest_framework import serializers
from .models import Category, Product, Review, WishlistItem

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]

class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)
    class Meta:
        model = Review
        fields = ["id", "user_name", "rating", "comment", "created_at"]
        read_only_fields = ["created_at"]
    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    in_stock = serializers.BooleanField(read_only=True)
    class Meta:
        model = Product
        fields = ["id", "category", "category_name", "name", "slug", "description", "price", "stock", "image_url", "is_active", "in_stock", "average_rating", "review_count", "created_at"]
        read_only_fields = ["slug", "created_at"]
    def get_average_rating(self, obj):
        if hasattr(obj, "_average_rating"):
            return round(obj._average_rating or 0, 1)
        value = obj.reviews.aggregate(value=Avg("rating"))["value"]
        return round(value or 0, 1)
    def get_review_count(self, obj):
        if hasattr(obj, "_review_count"):
            return obj._review_count
        return obj.reviews.count()

class ProductDetailSerializer(ProductSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)
    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + ["reviews"]

class WishlistSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()
    product_id = serializers.PrimaryKeyRelatedField(source="product", queryset=Product.objects.filter(is_active=True), write_only=True)
    class Meta:
        model = WishlistItem
        fields = ["id", "product", "product_id", "created_at"]
        read_only_fields = ["created_at"]
    def get_product(self, obj):
        product = obj.product
        if hasattr(obj, "_product_average_rating"):
            product._average_rating = obj._product_average_rating
        if hasattr(obj, "_product_review_count"):
            product._review_count = obj._product_review_count
        return ProductSerializer(product, context=self.context).data

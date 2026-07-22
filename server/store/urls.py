from django.urls import path
from .views import CategoryListCreateView, ProductDetailView, ProductListCreateView, ProductReviewView, WishlistDeleteView, WishlistView
urlpatterns = [path("categories/", CategoryListCreateView.as_view()), path("products/", ProductListCreateView.as_view()), path("products/<int:pk>/", ProductDetailView.as_view()), path("products/<int:pk>/reviews/", ProductReviewView.as_view()), path("wishlist/", WishlistView.as_view()), path("wishlist/<int:product_id>/", WishlistDeleteView.as_view())]

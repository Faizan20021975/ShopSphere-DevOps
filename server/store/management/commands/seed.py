from django.core.management.base import BaseCommand
from store.models import Category, Product

class Command(BaseCommand):
    def handle(self, *args, **options):
        data = {"Electronics": [("Noise-Cancelling Headphones", "Immersive wireless audio with 40-hour battery life.", 6999, 18, "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900"), ("Mechanical Keyboard", "Compact hot-swappable keyboard with tactile switches.", 4499, 12, "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=900")], "Fashion": [("Everyday Backpack", "Water-resistant backpack with padded laptop sleeve.", 1899, 25, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900"), ("Classic Sneakers", "Comfortable low-top sneakers for daily wear.", 2499, 20, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900")], "Home": [("Minimal Desk Lamp", "Adjustable warm LED lamp for focused work.", 1299, 15, "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=900"), ("Ceramic Coffee Set", "Hand-finished ceramic mug and pour-over set.", 1599, 10, "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?w=900")]}
        for category_name, products in data.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, description, price, stock, image_url in products:
                Product.objects.get_or_create(name=name, defaults={"category": category, "description": description, "price": price, "stock": stock, "image_url": image_url})
        self.stdout.write(self.style.SUCCESS("Sample catalog created."))

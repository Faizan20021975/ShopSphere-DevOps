from django.core.management.base import BaseCommand
from store.models import Category, Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        data = {
            "Electronics": [
                ("Noise-Cancelling Headphones", "Immersive wireless audio with 40-hour battery life.", 6999, 18, "/products/electronics-headphones.jpg"),
                ("Mechanical Keyboard", "Compact hot-swappable keyboard with tactile switches.", 4499, 12, "/products/electronics-keyboard.jpg"),
                ("Portable Bluetooth Speaker", "Compact wireless speaker with room-filling sound and all-day battery.", 2499, 22, "/products/electronics-speaker.jpg"),
                ("8-in-1 USB-C Hub", "A slim multiport adapter for connecting displays, storage and accessories.", 1899, 16, "/products/electronics-usb-c-hub.jpg"),
            ],
            "Fashion": [
                ("Everyday Backpack", "Water-resistant backpack with padded laptop sleeve.", 1899, 25, "/products/fashion-backpack.jpg"),
                ("Classic Sneakers", "Comfortable low-top sneakers for daily wear.", 2499, 20, "/products/fashion-sneakers.jpg"),
                ("Everyday Canvas Tote", "A sturdy, lightweight tote with room for daily essentials.", 899, 30, "/products/fashion-tote.jpg"),
                ("Polarized Sunglasses", "Lightweight sunglasses with polarized lenses for bright days.", 1499, 18, "/products/fashion-sunglasses.jpg"),
            ],
            "Home": [
                ("Minimal Desk Lamp", "Adjustable warm LED lamp for focused work.", 1299, 15, "/products/home-desk-lamp.jpg"),
                ("Ceramic Coffee Set", "Hand-finished ceramic mug and pour-over set.", 1599, 10, "/products/home-coffee-set.jpg"),
                ("Indoor Ceramic Planter", "A clean-lined planter that brings a touch of green to any room.", 799, 20, "/products/home-planter.jpg"),
                ("Soft Knit Throw Blanket", "A cozy, easy-care throw for the sofa or the end of the bed.", 1899, 12, "/products/home-throw-blanket.jpg"),
            ],
            "Shirts": [
                ("Oxford Everyday Shirt", "A versatile cotton button-down with a clean, comfortable fit.", 1799, 24, "/products/shirts-oxford.jpg"),
                ("Relaxed Linen Shirt", "A lightweight linen-blend shirt for easy everyday layering.", 2199, 16, "/products/shirts-linen.jpg"),
                ("Essential Cotton T-Shirt", "A soft cotton crew-neck tee with a comfortable everyday fit.", 999, 32, "/products/shirts-cotton-tee.jpg"),
                ("Striped Casual Shirt", "A relaxed button-down with a classic stripe pattern.", 1699, 18, "/products/shirts-striped.jpg"),
            ],
            "Jeans": [
                ("Classic Straight-Leg Jeans", "Durable denim in a timeless straight-leg fit.", 2499, 20, "/products/jeans-straight-leg.jpg"),
                ("Relaxed Denim Jeans", "An easy-fitting pair of jeans made for everyday wear.", 2699, 15, "/products/jeans-relaxed.jpg"),
                ("Tapered Fit Denim", "Versatile mid-rise jeans with a neat tapered leg.", 2799, 16, "/products/jeans-tapered.jpg"),
                ("Dark Wash Slim Jeans", "A deep indigo wash and streamlined fit for day-to-night wear.", 2899, 14, "/products/jeans-dark-wash.jpg"),
            ],
            "Pants": [
                ("Tailored Chino Pants", "Smart-casual chinos with a comfortable tapered fit.", 1999, 18, "/products/pants-chinos.jpg"),
                ("Everyday Cargo Pants", "Utility-inspired pants with practical side pockets.", 2299, 14, "/products/pants-cargo.jpg"),
                ("Stretch Cotton Trousers", "Polished cotton trousers with comfortable stretch for all-day wear.", 2299, 16, "/products/pants-trousers.jpg"),
                ("Relaxed Fit Joggers", "Soft, easy-moving joggers with a clean tapered profile.", 1599, 20, "/products/pants-joggers.jpg"),
            ],
            "Shoes": [
                ("Everyday Court Sneakers", "Comfortable low-top sneakers for daily walks and outings.", 2499, 20, "/products/shoes-court-sneakers.jpg"),
                ("Minimal Leather Sneakers", "Clean-profile sneakers designed to pair with any outfit.", 3299, 12, "/products/shoes-leather-sneakers.jpg"),
                ("Lightweight Running Shoes", "Breathable cushioned shoes for daily training and active days.", 3199, 14, "/products/shoes-running.jpg"),
                ("Classic Everyday Loafers", "Easy slip-on loafers with a versatile, understated shape.", 2999, 10, "/products/shoes-loafers.jpg"),
            ],
            "Jackets": [
                ("Utility Canvas Jacket", "A durable lightweight layer with a classic utility silhouette.", 3299, 10, "/products/jackets-utility-canvas.jpg"),
                ("Lightweight Bomber Jacket", "A versatile bomber jacket for cool days and evenings.", 3599, 8, "/products/jackets-bomber.jpg"),
                ("Classic Denim Jacket", "A timeless denim layer that works across seasons.", 3999, 9, "/products/jackets-denim.jpg"),
                ("Water-Resistant Windbreaker", "A packable outer layer for breezy commutes and light showers.", 3699, 11, "/products/jackets-windbreaker.jpg"),
            ],
            "Accessories": [
                ("Everyday Wristwatch", "A minimalist watch with a versatile everyday design.", 2999, 8, "/products/accessories-watch.jpg"),
                ("Everyday Crossbody Bag", "A practical crossbody bag for carrying everyday essentials.", 1899, 14, "/products/accessories-crossbody.jpg"),
                ("Everyday Sunglasses", "A lightweight classic frame with UV-protective lenses.", 1299, 17, "/products/accessories-sunglasses.jpg"),
                ("Slim Leather Wallet", "A compact wallet with practical card slots and a clean profile.", 1199, 22, "/products/accessories-wallet.jpg"),
            ],
        }
        for category_name, products in data.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, description, price, stock, image_url in products:
                product, created = Product.objects.get_or_create(
                    name=name,
                    defaults={
                        "category": category,
                        "description": description,
                        "price": price,
                        "stock": stock,
                        "image_url": image_url,
                    },
                )
                if not created and product.image_url != image_url:
                    product.image_url = image_url
                    product.save(update_fields=["image_url"])
        self.stdout.write(self.style.SUCCESS("Sample catalog with 36 products created or updated."))

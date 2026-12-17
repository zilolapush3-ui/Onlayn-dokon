from django.core.management.base import BaseCommand

from config.demo import demo_user
from shop.models import Category, Product

PRODUCTS = [
    ("Simsiz sichqoncha", "Kompyuter jihozlari", 120000, 25),
    ("Mexanik klaviatura", "Kompyuter jihozlari", 450000, 8),
    ("USB fleshka 64 GB", "Kompyuter jihozlari", 85000, 40),
    ("Quloqchin", "Audio", 199000, 15),
    ("Bluetooth kolonka", "Audio", 320000, 6),
    ("Daftar, 96 varaq", "Kanselyariya", 12000, 200),
    ("Gelli ruchka", "Kanselyariya", 4500, 500),
    ("Maktab ryukzagi", "Sumkalar", 240000, 12),
]


class Command(BaseCommand):
    help = "Namunaviy mahsulotlar va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        seller = demo_user("sotuvchi", "seller")
        demo_user("xaridor", "customer")
        for name, category, price, stock in PRODUCTS:
            Product.objects.get_or_create(
                name=name,
                defaults={
                    "seller": seller,
                    "category": Category.objects.get_or_create(name=category)[0],
                    "price": price,
                    "stock": stock,
                    "description": f"{category} bo'limidagi mahsulot.",
                },
            )
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))

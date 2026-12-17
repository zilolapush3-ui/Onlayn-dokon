import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import config.validators


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="Nomi")),
            ],
            options={"verbose_name": "Bo'lim", "verbose_name_plural": "Bo'limlar", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200, verbose_name="Nomi")),
                ("description", models.TextField(blank=True, verbose_name="Tavsif")),
                ("price", models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(1)], verbose_name="Narxi (so'm)")),
                ("stock", models.PositiveIntegerField(default=0, verbose_name="Ombordagi soni")),
                ("image", models.ImageField(blank=True, upload_to="products/", validators=[config.validators.validate_file_size], verbose_name="Rasm")),
                ("is_active", models.BooleanField(default=True, verbose_name="Sotuvda")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="products", to="shop.category", verbose_name="Bo'lim")),
                ("seller", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="products", to=settings.AUTH_USER_MODEL, verbose_name="Sotuvchi")),
            ],
            options={"verbose_name": "Mahsulot", "verbose_name_plural": "Mahsulotlar", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("address", models.CharField(max_length=255, verbose_name="Manzil")),
                ("status", models.CharField(choices=[("new", "Yangi"), ("shipped", "Yuborildi"), ("done", "Yetkazildi"), ("cancelled", "Bekor qilindi")], default="new", max_length=20, verbose_name="Holati")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Vaqti")),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="orders", to=settings.AUTH_USER_MODEL, verbose_name="Xaridor")),
            ],
            options={"verbose_name": "Buyurtma", "verbose_name_plural": "Buyurtmalar", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Soni")),
                ("price", models.DecimalField(decimal_places=2, max_digits=12, verbose_name="Narxi")),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="shop.order", verbose_name="Buyurtma")),
                ("product", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="order_items", to="shop.product", verbose_name="Mahsulot")),
            ],
            options={"verbose_name": "Buyurtma qatori", "verbose_name_plural": "Buyurtma qatorlari", "ordering": ["id"]},
        ),
    ]

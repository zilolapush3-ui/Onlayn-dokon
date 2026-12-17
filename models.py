from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from config.validators import validate_file_size


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Bo'lim"
        verbose_name_plural = "Bo'limlar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Sotuvchi",
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products", verbose_name="Bo'lim"
    )
    name = models.CharField("Nomi", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    price = models.DecimalField(
        "Narxi (so'm)", max_digits=12, decimal_places=2, validators=[MinValueValidator(1)]
    )
    stock = models.PositiveIntegerField("Ombordagi soni", default=0)
    image = models.ImageField(
        "Rasm", upload_to="products/", blank=True, validators=[validate_file_size]
    )
    is_active = models.BooleanField("Sotuvda", default=True)
    created_at = models.DateTimeField("Qo'shilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        SHIPPED = "shipped", "Yuborildi"
        DONE = "done", "Yetkazildi"
        CANCELLED = "cancelled", "Bekor qilindi"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
        verbose_name="Xaridor",
    )
    address = models.CharField("Manzil", max_length=255)
    status = models.CharField(
        "Holati", max_length=20, choices=Status.choices, default=Status.NEW
    )
    created_at = models.DateTimeField("Vaqti", auto_now_add=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Buyurtma #{self.pk}"

    @property
    def total(self):
        return sum(item.subtotal for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="Buyurtma"
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="order_items", verbose_name="Mahsulot"
    )
    quantity = models.PositiveIntegerField("Soni", validators=[MinValueValidator(1)])
    # Narx buyurtma vaqtida yozib qo'yiladi: keyin mahsulot narxi o'zgarsa ham chek o'zgarmaydi
    price = models.DecimalField("Narxi", max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Buyurtma qatori"
        verbose_name_plural = "Buyurtma qatorlari"
        ordering = ["id"]

    def __str__(self):
        return f"{self.product} x {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity

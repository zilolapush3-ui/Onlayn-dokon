from django.db import transaction
from django.db.models import F
from rest_framework import serializers

from .models import Category, Order, OrderItem, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    seller_name = serializers.CharField(source="seller.username", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "description", "price", "stock", "image", "is_active",
            "category", "category_name", "seller_name", "created_at",
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))
    product_name = serializers.CharField(source="product.name", read_only=True)
    subtotal = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ["product", "product_name", "quantity", "price", "subtotal"]
        read_only_fields = ["price"]  # narxni mijoz yubora olmaydi


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "address", "status", "items", "total", "created_at"]
        read_only_fields = ["status", "created_at"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Kamida bitta mahsulot tanlang.")
        products = [item["product"].pk for item in items]
        if len(products) != len(set(products)):
            raise serializers.ValidationError("Bir mahsulot ikki marta yozilgan.")
        return items

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        order = Order.objects.create(**validated_data)
        for item in items:
            product, quantity = item["product"], item["quantity"]
            # Qoldiq yetarli bo'lsagina kamayadi. Tekshirish va kamaytirish bitta so'rovda
            updated = Product.objects.filter(pk=product.pk, stock__gte=quantity).update(
                stock=F("stock") - quantity
            )
            if not updated:
                raise serializers.ValidationError(
                    {"items": f"{product.name}: omborda yetarli emas."}
                )
            OrderItem.objects.create(
                order=order, product=product, quantity=quantity, price=product.price
            )
        return order

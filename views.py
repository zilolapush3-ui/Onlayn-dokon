from django.db import transaction
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import ProductFilter
from .models import Category, Order, Product
from .permissions import IsAdminOrReadOnly, IsSellerOrReadOnly
from .serializers import CategorySerializer, OrderSerializer, ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category", "seller")
    serializer_class = ProductSerializer
    permission_classes = [IsSellerOrReadOnly]
    filterset_class = ProductFilter
    search_fields = ["name", "description"]
    ordering_fields = ["price", "name", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_authenticated:
            # Sotuvchi sotuvdan olingan mahsulotlarini ham ko'radi
            return queryset.filter(is_active=True) | queryset.filter(seller=user)
        return queryset.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)

    def perform_destroy(self, instance):
        # Buyurtmalarda qatnashgan mahsulot o'chirilmaydi, sotuvdan olinadi
        if instance.order_items.exists():
            instance.is_active = False
            instance.save(update_fields=["is_active"])
        else:
            instance.delete()


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """Har kim faqat o'z buyurtmalarini ko'radi."""

    queryset = Order.objects.prefetch_related("items__product")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if getattr(self, "swagger_fake_view", False) or self.request.user.is_staff:
            return queryset
        return queryset.filter(customer=self.request.user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @extend_schema(summary="Buyurtmani bekor qilish", request=None, responses=OrderSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        with transaction.atomic():
            # Holat faqat bir marta o'zgaradi, shuning uchun qoldiq ikki marta qaytib ketmaydi
            changed = Order.objects.filter(pk=order.pk, status=Order.Status.NEW).update(
                status=Order.Status.CANCELLED
            )
            if not changed:
                raise ValidationError({"detail": "Faqat yangi buyurtmani bekor qilish mumkin."})
            for item in order.items.all():
                Product.objects.filter(pk=item.product_id).update(stock=F("stock") + item.quantity)
        order.refresh_from_db()
        return Response(self.get_serializer(order).data)

    @extend_schema(summary="Chekni yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        order = self.get_object()
        created = timezone.localtime(order.created_at)
        lines = [f"CHEK #{order.pk}", f"Sana: {created:%d.%m.%Y %H:%M}", f"Manzil: {order.address}", ""]
        for item in order.items.all():
            lines.append(f"{item.product.name}: {item.quantity} x {item.price} = {item.subtotal} so'm")
        lines += ["", f"JAMI: {order.total} so'm"]
        response = HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="chek_{order.pk}.txt"'
        return response

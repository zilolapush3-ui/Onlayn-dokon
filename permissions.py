from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnly(BasePermission):
    """O'qish hammaga, o'zgartirish faqat adminga."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(request.user and request.user.is_staff)


class IsSellerOrReadOnly(BasePermission):
    """Mahsulotni sotuvchi qo'shadi, faqat egasi o'zgartiradi."""

    message = "Bu amal faqat mahsulot egasi bo'lgan sotuvchi uchun."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return user.is_authenticated and (user.is_staff or user.role == "seller")

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_staff or obj.seller_id == request.user.id

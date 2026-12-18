from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_cook(user):
    return bool(user and user.is_authenticated and (user.is_staff or user.role == "cook"))


class IsCook(BasePermission):
    message = "Bu amal faqat oshpaz uchun."

    def has_permission(self, request, view):
        return is_cook(request.user)


class IsCookOrReadOnly(BasePermission):
    """Menyuni hamma ko'radi, faqat oshpaz o'zgartiradi."""

    message = "Menyuni faqat oshpaz o'zgartiradi."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or is_cook(request.user)

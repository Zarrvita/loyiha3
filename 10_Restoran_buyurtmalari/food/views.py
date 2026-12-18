from django.db.models import ProtectedError
from django.http import HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import DishFilter
from .models import Category, Dish, Order
from .permissions import IsCook, IsCookOrReadOnly, is_cook
from .serializers import CategorySerializer, DishSerializer, OrderSerializer, StatusSerializer


class ProtectedDeleteMixin:
    """Bog'langan yozuvi bor obyekt o'chirilsa, 500 o'rniga tushunarli 400 qaytadi."""

    protected_message = "Bu yozuv boshqa ma'lumotlarda ishlatilgan."

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({"detail": self.protected_message})


class CategoryViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsCookOrReadOnly]
    search_fields = ["name"]
    protected_message = "Bo'limda taomlar bor, avval ularni boshqa bo'limga o'tkazing."


class DishViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Dish.objects.select_related("category")
    serializer_class = DishSerializer
    permission_classes = [IsCookOrReadOnly]
    filterset_class = DishFilter
    search_fields = ["name", "description"]
    ordering_fields = ["price", "name", "cook_minutes"]
    protected_message = "Bu taom buyurtmalarda bor. O'chirish o'rniga 'Mavjud' belgisini olib tashlang."


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Mijoz o'z buyurtmalarini, oshpaz hamma buyurtmalarni ko'radi."""

    queryset = Order.objects.select_related("customer").prefetch_related("items__dish")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status"]
    ordering_fields = ["created_at", "total"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if getattr(self, "swagger_fake_view", False) or is_cook(self.request.user):
            return queryset
        return queryset.filter(customer=self.request.user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @extend_schema(summary="Buyurtma holatini o'zgartirish", request=StatusSerializer, responses=OrderSerializer)
    @action(detail=True, methods=["post"], url_path="status", permission_classes=[IsCook])
    def set_status(self, request, pk=None):
        order = self.get_object()
        data = StatusSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        new_status = data.validated_data["status"]
        if new_status not in Order.NEXT_STATUS.get(order.status, []):
            raise ValidationError(
                {"status": f"'{order.get_status_display()}' holatidan bu holatga o'tib bo'lmaydi."}
            )
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(order).data)

    @extend_schema(summary="Buyurtmani bekor qilish", request=None, responses=OrderSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.customer_id != request.user.id:
            raise PermissionDenied("Faqat o'z buyurtmangizni bekor qila olasiz.")
        if order.status != Order.Status.NEW:
            raise ValidationError({"detail": "Tayyorlanishi boshlangan buyurtmani bekor qilib bo'lmaydi."})
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(order).data)

    @extend_schema(summary="Chekni yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        order = self.get_object()
        lines = [f"CHEK #{order.pk}", f"Mijoz: {order.customer.username}", "-" * 30]
        for item in order.items.all():
            lines.append(f"{item.dish.name} x {item.quantity} = {item.price * item.quantity} so'm")
        lines += ["-" * 30, f"Jami: {order.total} so'm", f"Holati: {order.get_status_display()}"]
        response = HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="chek_{order.pk}.txt"'
        return response

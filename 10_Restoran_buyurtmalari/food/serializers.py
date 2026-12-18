from django.db import transaction
from rest_framework import serializers

from .models import Category, Dish, Order, OrderItem

MIN_ORDER = 30000


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "position"]


class DishSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Dish
        fields = [
            "id", "name", "description", "category", "category_name", "price",
            "cook_minutes", "is_spicy", "is_available", "photo",
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    dish_name = serializers.CharField(source="dish.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["dish", "dish_name", "quantity", "price"]
        read_only_fields = ["price"]

    def validate_dish(self, dish):
        if not dish.is_available:
            raise serializers.ValidationError(f"'{dish.name}' hozir yo'q.")
        return dish


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    customer_name = serializers.CharField(source="customer.username", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id", "customer_name", "status", "status_display", "address", "phone",
            "comment", "total", "created_at", "items",
        ]
        read_only_fields = ["status", "total", "created_at"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Kamida bitta taom tanlang.")
        dish_ids = [item["dish"].pk for item in items]
        if len(dish_ids) != len(set(dish_ids)):
            raise serializers.ValidationError("Bir taomni ikki marta yozmang, sonini oshiring.")
        return items

    def validate(self, attrs):
        total = sum(item["dish"].price * item["quantity"] for item in attrs["items"])
        if total < MIN_ORDER:
            raise serializers.ValidationError({"items": f"Eng kam buyurtma {MIN_ORDER} so'm."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        order = Order.objects.create(**validated_data)
        # Narx shu paytdagi menyudan olinadi va qatorda saqlanadi
        OrderItem.objects.bulk_create(
            OrderItem(order=order, dish=item["dish"], quantity=item["quantity"], price=item["dish"].price)
            for item in items
        )
        order.total = sum(item["dish"].price * item["quantity"] for item in items)
        order.save(update_fields=["total"])
        return order


class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)

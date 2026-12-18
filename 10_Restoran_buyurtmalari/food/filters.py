import django_filters as filters

from .models import Dish


class DishFilter(filters.FilterSet):
    price_min = filters.NumberFilter(field_name="price", lookup_expr="gte", label="Eng past narx")
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte", label="Eng yuqori narx")
    available = filters.BooleanFilter(field_name="is_available", label="Hozir bor")

    class Meta:
        model = Dish
        fields = ["category", "is_spicy"]

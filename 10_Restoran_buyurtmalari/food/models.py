from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

from config.validators import validate_file_size

phone_validator = RegexValidator(r"^\+998\d{9}$", "Telefon +998901234567 ko'rinishida bo'lsin.")


def money(value):
    return f"{value:,} so'm".replace(",", " ")


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)
    position = models.PositiveSmallIntegerField("Tartib raqami", default=0)

    class Meta:
        verbose_name = "Bo'lim"
        verbose_name_plural = "Bo'limlar"
        ordering = ["position", "name"]

    def __str__(self):
        return self.name


class Dish(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="dishes", verbose_name="Bo'lim"
    )
    name = models.CharField("Nomi", max_length=150, unique=True)
    description = models.TextField("Tarkibi", blank=True)
    price = models.PositiveIntegerField("Narxi (so'm)", validators=[MinValueValidator(1000)])
    cook_minutes = models.PositiveSmallIntegerField(
        "Tayyorlash vaqti (daqiqa)", default=15, validators=[MinValueValidator(1)]
    )
    is_spicy = models.BooleanField("Achchiq", default=False)
    is_available = models.BooleanField("Mavjud", default=True)
    photo = models.ImageField("Rasm", upload_to="dishes/", blank=True, validators=[validate_file_size])

    class Meta:
        verbose_name = "Taom"
        verbose_name_plural = "Taomlar"
        # Menyu bo'limlar tartibida chiqadi
        ordering = ["category__position", "category__name", "name"]

    def __str__(self):
        return self.name

    @property
    def price_label(self):
        return money(self.price)


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        COOKING = "cooking", "Tayyorlanmoqda"
        READY = "ready", "Tayyor"
        DELIVERED = "delivered", "Topshirildi"
        CANCELLED = "cancelled", "Bekor qilindi"

    # Qaysi holatdan qaysi holatlarga o'tish mumkin
    NEXT_STATUS = {
        "new": ["cooking", "cancelled"],
        "cooking": ["ready"],
        "ready": ["delivered"],
    }

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
        verbose_name="Mijoz",
    )
    status = models.CharField("Holati", max_length=20, choices=Status.choices, default=Status.NEW)
    address = models.CharField("Yetkazish manzili", max_length=255)
    phone = models.CharField("Telefon", max_length=20, validators=[phone_validator])
    comment = models.TextField("Izoh", blank=True)
    total = models.PositiveIntegerField("Jami (so'm)", default=0)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)
    updated_at = models.DateTimeField("O'zgargan", auto_now=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Buyurtma #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="Buyurtma"
    )
    dish = models.ForeignKey(
        Dish, on_delete=models.PROTECT, related_name="order_items", verbose_name="Taom"
    )
    quantity = models.PositiveSmallIntegerField(
        "Soni", validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    price = models.PositiveIntegerField("Narxi (buyurtma paytida)")

    class Meta:
        verbose_name = "Buyurtma qatori"
        verbose_name_plural = "Buyurtma qatorlari"
        ordering = ["id"]

    def __str__(self):
        return f"{self.dish} x {self.quantity}"

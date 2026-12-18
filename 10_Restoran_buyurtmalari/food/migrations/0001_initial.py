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
                ("position", models.PositiveSmallIntegerField(default=0, verbose_name="Tartib raqami")),
            ],
            options={"verbose_name": "Bo'lim", "verbose_name_plural": "Bo'limlar", "ordering": ["position", "name"]},
        ),
        migrations.CreateModel(
            name="Dish",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=150, unique=True, verbose_name="Nomi")),
                ("description", models.TextField(blank=True, verbose_name="Tarkibi")),
                ("price", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1000)], verbose_name="Narxi (so'm)")),
                ("cook_minutes", models.PositiveSmallIntegerField(default=15, validators=[django.core.validators.MinValueValidator(1)], verbose_name="Tayyorlash vaqti (daqiqa)")),
                ("is_spicy", models.BooleanField(default=False, verbose_name="Achchiq")),
                ("is_available", models.BooleanField(default=True, verbose_name="Mavjud")),
                ("photo", models.ImageField(blank=True, upload_to="dishes/", validators=[config.validators.validate_file_size], verbose_name="Rasm")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="dishes", to="food.category", verbose_name="Bo'lim")),
            ],
            options={"verbose_name": "Taom", "verbose_name_plural": "Taomlar", "ordering": ["category__position", "category__name", "name"]},
        ),
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("new", "Yangi"), ("cooking", "Tayyorlanmoqda"), ("ready", "Tayyor"), ("delivered", "Topshirildi"), ("cancelled", "Bekor qilindi")], default="new", max_length=20, verbose_name="Holati")),
                ("address", models.CharField(max_length=255, verbose_name="Yetkazish manzili")),
                ("phone", models.CharField(max_length=20, validators=[django.core.validators.RegexValidator("^\\+998\\d{9}$", "Telefon +998901234567 ko'rinishida bo'lsin.")], verbose_name="Telefon")),
                ("comment", models.TextField(blank=True, verbose_name="Izoh")),
                ("total", models.PositiveIntegerField(default=0, verbose_name="Jami (so'm)")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="O'zgargan")),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="orders", to=settings.AUTH_USER_MODEL, verbose_name="Mijoz")),
            ],
            options={"verbose_name": "Buyurtma", "verbose_name_plural": "Buyurtmalar", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(20)], verbose_name="Soni")),
                ("price", models.PositiveIntegerField(verbose_name="Narxi (buyurtma paytida)")),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="food.order", verbose_name="Buyurtma")),
                ("dish", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="order_items", to="food.dish", verbose_name="Taom")),
            ],
            options={"verbose_name": "Buyurtma qatori", "verbose_name_plural": "Buyurtma qatorlari", "ordering": ["id"]},
        ),
    ]

from django.core.management.base import BaseCommand

from config.demo import demo_user
from food.models import Category, Dish, Order, OrderItem

MENU = [
    ("Salatlar", 1, "Achchiq-chuchuk", 12000, True, "Pomidor, piyoz, achchiq qalampir."),
    ("Salatlar", 1, "Olivye", 18000, False, "Kartoshka, tuxum, tovuq go'shti, mayonez."),
    ("Sho'rvalar", 2, "Mastava", 22000, False, "Guruch, go'sht va sabzavotli sho'rva."),
    ("Sho'rvalar", 2, "Lag'mon sho'rva", 25000, True, "Qo'lda cho'zilgan ugra va achchiq qayla."),
    ("Issiq taomlar", 3, "To'y oshi", 35000, False, "Devzira guruch, qo'y go'shti, sariq sabzi."),
    ("Issiq taomlar", 3, "Manti", 30000, False, "Bug'da pishgan, qiyma va piyozli."),
    ("Issiq taomlar", 3, "Qozon kabob", 48000, False, "Kartoshka bilan qovurilgan qo'zichoq go'shti."),
    ("Ichimliklar", 4, "Ko'k choy", 5000, False, "Bir choynak."),
    ("Ichimliklar", 4, "Kompot", 8000, False, "Uy usulida tayyorlangan mevali ichimlik."),
]


class Command(BaseCommand):
    help = "Namunaviy menyu va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        demo_user("oshpaz", "cook")
        customer = demo_user("mijoz", "customer")
        for category, position, name, price, spicy, text in MENU:
            Dish.objects.get_or_create(
                name=name,
                defaults={
                    "category": Category.objects.get_or_create(name=category, defaults={"position": position})[0],
                    "price": price,
                    "is_spicy": spicy,
                    "description": text,
                },
            )
        if not Order.objects.filter(customer=customer).exists():
            order = Order.objects.create(
                customer=customer, address="Toshkent, Navoiy ko'chasi, 5-uy",
                phone="+998901234567", status=Order.Status.COOKING,
            )
            for name, quantity in [("To'y oshi", 2), ("Ko'k choy", 1)]:
                dish = Dish.objects.get(name=name)
                OrderItem.objects.create(order=order, dish=dish, quantity=quantity, price=dish.price)
            order.total = sum(item.price * item.quantity for item in order.items.all())
            order.save(update_fields=["total"])
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))

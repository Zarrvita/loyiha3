from io import BytesIO

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APITestCase

from users.models import User

from .models import Category, Dish, Order, OrderItem


class FoodTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.customer = User.objects.create_user("ali", "ali@test.uz", "x")
        self.customer2 = User.objects.create_user("vali", "vali@test.uz", "x")
        self.cook = User.objects.create_user("lola", "lola@test.uz", "x", role="cook")
        self.salads = Category.objects.create(name="Salatlar", position=1)
        self.hot = Category.objects.create(name="Issiq taomlar", position=2)
        self.plov = Dish.objects.create(category=self.hot, name="Osh", price=35000)
        self.salad = Dish.objects.create(
            category=self.salads, name="Achchiq-chuchuk", price=12000, is_spicy=True
        )

    def order(self, items, **extra):
        data = {"address": "Navoiy 5", "phone": "+998901234567", "items": items, **extra}
        return self.client.post("/api/orders/", data, format="json")

    def make_order(self, user=None, status="new"):
        order = Order.objects.create(
            customer=user or self.customer, address="Navoiy 5", phone="+998901234567",
            total=35000, status=status,
        )
        OrderItem.objects.create(order=order, dish=self.plov, quantity=1, price=35000)
        return order

    def test_cook_adds_dish_with_photo(self):
        data = {"name": "Manti", "category": self.hot.pk, "price": 30000}
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.post("/api/dishes/", data).status_code, 403)
        buffer = BytesIO()
        Image.new("RGB", (10, 10), "orange").save(buffer, "PNG")
        data["photo"] = SimpleUploadedFile("manti.png", buffer.getvalue(), content_type="image/png")
        self.client.force_authenticate(self.cook)
        response = self.client.post("/api/dishes/", data, format="multipart")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn("/media/dishes/", response.data["photo"])

    def test_cook_role_is_not_open(self):
        data = {"username": "xaker", "email": "x@test.uz", "password": "Murakkab#2026", "role": "cook"}
        self.assertEqual(self.client.post("/api/auth/register/", data).status_code, 400)

    def test_order_total_and_price_snapshot(self):
        items = [{"dish": self.plov.pk, "quantity": 2}, {"dish": self.salad.pk, "quantity": 1}]
        self.assertEqual(self.order(items).status_code, 401)
        self.client.force_authenticate(self.customer)
        response = self.order(items)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual((response.data["total"], response.data["status"]), (82000, "new"))
        self.plov.price = 50000
        self.plov.save()
        data = self.client.get(f"/api/orders/{response.data['id']}/").data
        self.assertEqual((data["total"], data["items"][0]["price"]), (82000, 35000))

    def test_order_validation(self):
        self.client.force_authenticate(self.customer)
        self.salad.is_available = False
        self.salad.save()
        cases = [
            [],
            [{"dish": self.plov.pk, "quantity": 1}, {"dish": self.plov.pk, "quantity": 1}],
            [{"dish": self.salad.pk, "quantity": 3}],
            [{"dish": self.plov.pk, "quantity": 0}],
            [{"dish": self.plov.pk, "quantity": 21}],
            [{"dish": 999, "quantity": 1}],
        ]
        for items in cases:
            with self.subTest(items=items):
                self.assertEqual(self.order(items).status_code, 400)
        tea = Dish.objects.create(category=self.hot, name="Choy", price=5000)
        self.assertEqual(self.order([{"dish": tea.pk, "quantity": 2}]).status_code, 400)
        one_plov = [{"dish": self.plov.pk, "quantity": 1}]
        self.assertEqual(self.order(one_plov, phone="12345").status_code, 400)
        self.assertEqual(self.order(one_plov).status_code, 201)

    def test_status_workflow(self):
        url = f"/api/orders/{self.make_order().pk}/status/"
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.post(url, {"status": "cooking"}).status_code, 403)
        self.client.force_authenticate(self.cook)
        self.assertEqual(self.client.post(url, {"status": "ready"}).status_code, 400)
        for status in ["cooking", "ready", "delivered"]:
            self.assertEqual(self.client.post(url, {"status": status}).data["status"], status)
        self.assertEqual(self.client.post(url, {"status": "cooking"}).status_code, 400)
        self.assertEqual(self.client.post(url, {"status": "xato"}).status_code, 400)

    def test_customer_cancels_only_new_order(self):
        order = self.make_order()
        cooking = self.make_order(status="cooking")
        self.client.force_authenticate(self.customer2)
        self.assertEqual(self.client.post(f"/api/orders/{order.pk}/cancel/").status_code, 404)
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.post(f"/api/orders/{order.pk}/cancel/").data["status"], "cancelled")
        self.assertEqual(self.client.post(f"/api/orders/{cooking.pk}/cancel/").status_code, 400)

    def test_orders_are_private(self):
        self.make_order()
        self.make_order(user=self.customer2, status="ready")
        self.assertEqual(self.client.get("/api/orders/").status_code, 401)
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.get("/api/orders/").data["count"], 1)
        self.client.force_authenticate(self.cook)
        self.assertEqual(self.client.get("/api/orders/").data["count"], 2)
        self.assertEqual(self.client.get("/api/orders/", {"status": "ready"}).data["count"], 1)

    def test_menu_filters_and_order(self):
        url = "/api/dishes/"
        self.assertEqual(self.client.get(url, {"is_spicy": "true"}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"price_max": 20000}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"category": self.hot.pk}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"search": "osh"}).data["count"], 1)
        names = [dish["name"] for dish in self.client.get(url).data["results"]]
        self.assertEqual(names, ["Achchiq-chuchuk", "Osh"])  # bo'limlar tartibida
        self.assertEqual(self.client.get(url, {"ordering": "-price"}).data["results"][0]["name"], "Osh")
        self.salad.is_available = False
        self.salad.save()
        self.assertEqual(self.client.get(url, {"available": "true"}).data["count"], 1)

    def test_dish_in_orders_cannot_be_deleted(self):
        self.make_order()
        self.client.force_authenticate(self.cook)
        self.assertEqual(self.client.delete(f"/api/dishes/{self.plov.pk}/").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/dishes/{self.salad.pk}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/categories/{self.hot.pk}/").status_code, 400)

    def test_receipt_download(self):
        url = f"/api/orders/{self.make_order().pk}/receipt/"
        self.client.force_authenticate(self.customer)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertIn("Osh x 1 = 35000 so'm", response.content.decode())
        self.client.force_authenticate(self.customer2)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_pagination(self):
        for number in range(11):
            Dish.objects.create(category=self.hot, name=f"Taom {number}", price=10000)
        data = self.client.get("/api/dishes/", {"page": 2}).data
        self.assertEqual((data["count"], len(data["results"])), (13, 3))

# Restoran buyurtmalari

Restoran menyusi, onlayn buyurtma berish va oshxonada buyurtma holatini kuzatish tizimi.

**Jonli sayt:** https://drf-restoran-buyurtma.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-restoran-buyurtma.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-restoran-buyurtma.onrender.com/csr/ |
| Swagger hujjati | https://drf-restoran-buyurtma.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-restoran-buyurtma.onrender.com/api/redoc/ |
| API | https://drf-restoran-buyurtma.onrender.com/api/ |

> Sayt bepul hostingda turibdi. 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi ochilish 1 daqiqagacha cho'ziladi. Uxlab turgach, saytda kiritilgan yangi ma'lumotlar o'chib, namunaviy holat tiklanadi.

## Texnologiyalar

Python 3.13, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, SQLite (PostgreSQL ham mumkin).

## Kompyuterda ishga tushirish (Windows)

Python 3.12 yoki undan yangisi o'rnatilgan bo'lishi kerak. Loyiha papkasida terminal oching:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

So'ng brauzerda http://127.0.0.1:8000/ manzilini oching.

Testlarni ishga tushirish:

```
python manage.py test
```

## Namunaviy foydalanuvchilar

`seed` buyrug'i quyidagilarni yaratadi. Hammasining paroli: `Demo#2026`

| Foydalanuvchi | Rol |
| --- | --- |
| `oshpaz` | Oshpaz |
| `mijoz` | Mijoz |

## Ma'lumotlar bazasi

- Category: menyu bo'limi (name, position)
- Dish: taom (category, name, description, price, cook_minutes, is_spicy, is_available, photo)
- Order: buyurtma (customer, status, address, phone, comment, total)
- OrderItem: buyurtma qatori (order, dish, quantity, price)

## Loyiha qoidalari

- Buyurtma bitta so'rovda bir nechta taom bilan yuboriladi (ichma-ich serializer).
- Bir taom ro'yxatda ikki marta yozilmaydi, soni 1 dan 20 gacha, mavjud bo'lmagan taomni buyurtma qilib bo'lmaydi.
- Eng kam buyurtma 30 000 so'm, jami summani server hisoblaydi.
- Narx buyurtma paytida saqlanadi: keyin menyudagi narx o'zgarsa, eski buyurtma o'zgarmaydi.
- Holatlar tartibi: Yangi -> Tayyorlanmoqda -> Tayyor -> Topshirildi, holatni faqat oshpaz o'zgartiradi.
- Mijoz buyurtmani faqat 'Yangi' holatida bekor qila oladi.
- Buyurtmalarda bor taomni o'chirib bo'lmaydi, uni 'mavjud emas' qilib qo'yish kerak.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET | /api/dishes/ | Menyu (filtr, qidiruv, tartiblash) | Hamma |
| POST, PATCH, DELETE | /api/dishes/ | Taom qo'shish (rasm bilan), o'zgartirish | Oshpaz |
| POST | /api/orders/ | Buyurtma berish (taomlar ro'yxati bilan) | Kirgan foydalanuvchi |
| GET | /api/orders/ | Mening buyurtmalarim (oshpazga hammasi) | Kirgan foydalanuvchi |
| POST | /api/orders/{id}/status/ | Buyurtma holatini o'zgartirish | Oshpaz |
| POST | /api/orders/{id}/cancel/ | Buyurtmani bekor qilish | Buyurtma egasi |
| GET | /api/orders/{id}/receipt/ | Chekni yuklab olish | Buyurtma egasi, oshpaz |
| CRUD | /api/categories/ | Menyu bo'limlari | O'qish: hamma, yozish: oshpaz |

Hisob bilan ishlash:

| Metod | Manzil | Vazifasi |
| --- | --- | --- |
| POST | /api/auth/register/ | Ro'yxatdan o'tish |
| POST | /api/auth/login/ | Kirish, JWT olish (access, refresh) |
| POST | /api/auth/refresh/ | Access tokenni yangilash |
| POST | /api/auth/logout/ | Chiqish, refresh tokenni bekor qilish |
| POST | /api/auth/token/ | Oddiy Token olish |
| GET, PATCH | /api/auth/me/ | Mening profilim |
| POST | /api/auth/change-password/ | Parolni almashtirish |

Filtr, qidiruv va tartiblash namunalari: `?category=2, ?price_min=10000, ?price_max=30000, ?is_spicy=true, ?available=true, ?search=osh, ?ordering=-price; buyurtmalar: ?status=cooking`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Dizayn

Iliq restoran menyusi uslubi: krem fon, pomidor-qizil rang, yopishqoq (sticky) yuqori panel va dumaloq tugmalar, taomlar bo'limlarga ajratilgan ikki ustunli menyu ro'yxatida nuqtali chiziq bilan narxga ulanadi.

Dizayn fayllari: `templates/base.html`, `templates/ssr.html`, `static/css/style.css`, `static/js/card.js`.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `food/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `food/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `food/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `food/filters.py`, `food/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `food/tests.py`, `users/tests.py`, `/api/docs/` |
| API xavfsizligi | `config/settings.py`, `config/validators.py`, `config/storage.py` |
| Deploy | `build.sh`, `render.yaml`, `requirements.txt` |

## GitHub'ga yuklash

GitHub'da bo'sh repozitoriy oching, keyin loyiha papkasida:

```
git init
git add .
git commit -m "Birinchi versiya"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/REPO.git
git push -u origin main
```

`.env` va `db.sqlite3` fayllari yuklanmaydi, ular `.gitignore` ichida yozilgan.

## Loyihani topshirish

O'qituvchiga ikkita havola yuboriladi:

1. GitHub repozitoriyingiz manzili.
2. Jonli sayt manzili: https://drf-restoran-buyurtma.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Promokod: buyurtmaga foizli chegirma qo'llash va uni testlash.
- Taomga 1 dan 5 gacha baho berish va menyuda o'rtacha bahoni chiqarish.
- Oshpaz uchun kunlik hisobot: eng ko'p sotilgan 5 ta taom va kunlik tushum.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.

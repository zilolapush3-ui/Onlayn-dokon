# Onlayn do'kon

Mahsulotlar katalogi, buyurtma berish, ombor qoldig'ini hisoblash va chek yuklab olish tizimi.

**Jonli sayt:** https://drf-onlayn-dokon.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-onlayn-dokon.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-onlayn-dokon.onrender.com/csr/ |
| Swagger hujjati | https://drf-onlayn-dokon.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-onlayn-dokon.onrender.com/api/redoc/ |
| API | https://drf-onlayn-dokon.onrender.com/api/ |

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
| `sotuvchi` | Sotuvchi |
| `xaridor` | Xaridor |

## Ma'lumotlar bazasi

- Category: bo'lim (name)
- Product: mahsulot (seller, category, name, price, stock, image, is_active)
- Order: buyurtma (customer, address, status, created_at)
- OrderItem: buyurtma qatori (order, product, quantity, price)

## Loyiha qoidalari

- Narx mijozdan olinmaydi, har doim bazadagi narx ishlatiladi.
- Omborda yetarli mahsulot bo'lmasa, buyurtma to'liq bekor bo'ladi (tranzaksiya).
- Buyurtma berilganda qoldiq kamayadi, bekor qilinganda qaytadi.
- Faqat yangi holatdagi buyurtmani bekor qilish mumkin.
- Sotuvchi faqat o'z mahsulotini o'zgartira oladi.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET | /api/products/ | Mahsulotlar ro'yxati (filtr, qidiruv, tartiblash) | Hamma |
| POST | /api/products/ | Mahsulot qo'shish (rasm bilan) | Sotuvchi |
| PATCH, DELETE | /api/products/{id}/ | Mahsulotni o'zgartirish, o'chirish | Mahsulot egasi |
| POST | /api/orders/ | Buyurtma berish | Kirgan foydalanuvchi |
| GET | /api/orders/ | Mening buyurtmalarim | Kirgan foydalanuvchi |
| POST | /api/orders/{id}/cancel/ | Buyurtmani bekor qilish | Buyurtma egasi |
| GET | /api/orders/{id}/receipt/ | Chekni fayl qilib yuklab olish | Buyurtma egasi |
| CRUD | /api/categories/ | Bo'limlar | O'qish: hamma, yozish: admin |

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

Filtr, qidiruv va tartiblash namunalari: `?category=1, ?price_min=1000, ?price_max=50000, ?in_stock=true, ?search=daftar, ?ordering=-price`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `shop/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `shop/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `shop/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `shop/filters.py`, `shop/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `shop/tests.py`, `users/tests.py`, `/api/docs/` |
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
2. Jonli sayt manzili: https://drf-onlayn-dokon.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Mahsulotga sharh va baho qoldirish imkonini qo'shish.
- Chegirma foizi maydonini qo'shib, yakuniy narxni hisoblash.
- Sotuvchi uchun eng ko'p sotilgan 5 ta mahsulot hisobotini chiqarish.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.

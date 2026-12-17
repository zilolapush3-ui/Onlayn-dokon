from io import BytesIO

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APITestCase

from users.models import User

from .models import Category, Product


def make_image():
    buffer = BytesIO()
    Image.new("RGB", (10, 10), "red").save(buffer, "PNG")
    return SimpleUploadedFile("rasm.png", buffer.getvalue(), content_type="image/png")


class ShopTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.customer = User.objects.create_user("ali", "ali@test.uz", "x")
        self.other = User.objects.create_user("vali", "vali@test.uz", "x")
        self.seller = User.objects.create_user("lola", "lola@test.uz", "x", role="seller")
        self.seller2 = User.objects.create_user("nodir", "nodir@test.uz", "x", role="seller")
        self.category = Category.objects.create(name="Kanselyariya")
        self.pen = self.make_product("Ruchka", 3000, 10)
        self.book = self.make_product("Daftar", 8000, 5)

    def make_product(self, name, price, stock):
        return Product.objects.create(
            seller=self.seller, category=self.category, name=name, price=price, stock=stock
        )

    def order(self, *items):
        data = {
            "address": "Toshkent, Navoiy ko'chasi 1",
            "items": [{"product": product.pk, "quantity": quantity} for product, quantity in items],
        }
        return self.client.post("/api/orders/", data, format="json")

    def test_filter_search_ordering(self):
        url = "/api/products/"
        self.assertEqual(self.client.get(url).data["count"], 2)
        self.assertEqual(self.client.get(url, {"price_min": 5000}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"search": "ruchka"}).data["count"], 1)
        results = self.client.get(url, {"ordering": "-price"}).data["results"]
        self.assertEqual(results[0]["name"], "Daftar")

    def test_seller_creates_product_with_image(self):
        data = {"name": "Qalam", "price": "1500", "stock": 3, "category": self.category.pk}
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.post("/api/products/", data).status_code, 403)
        self.client.force_authenticate(self.seller)
        response = self.client.post(
            "/api/products/", {**data, "image": make_image()}, format="multipart"
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn("/media/products/", response.data["image"])
        self.assertEqual(response.data["seller_name"], "lola")

    def test_fake_image_is_rejected(self):
        self.client.force_authenticate(self.seller)
        fake = SimpleUploadedFile("rasm.png", b"bu rasm emas", content_type="image/png")
        response = self.client.patch(
            f"/api/products/{self.pen.pk}/", {"image": fake}, format="multipart"
        )
        self.assertEqual(response.status_code, 400)

    def test_seller_cannot_edit_others_product(self):
        self.client.force_authenticate(self.seller2)
        url = f"/api/products/{self.pen.pk}/"
        self.assertEqual(self.client.patch(url, {"price": 1}).status_code, 403)
        self.client.force_authenticate(self.seller)
        self.assertEqual(self.client.patch(url, {"price": 3500}).status_code, 200)

    def test_order_calculates_total_and_stock(self):
        self.client.force_authenticate(self.customer)
        response = self.order((self.pen, 2), (self.book, 1))
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["total"], "14000.00")
        self.pen.refresh_from_db()
        self.assertEqual(self.pen.stock, 8)

    def test_order_fails_completely_when_stock_is_low(self):
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.order((self.pen, 2), (self.book, 99)).status_code, 400)
        self.pen.refresh_from_db()
        self.assertEqual(self.pen.stock, 10)
        self.assertEqual(self.client.get("/api/orders/").data["count"], 0)

    def test_order_validation(self):
        self.assertEqual(self.order((self.pen, 1)).status_code, 401)
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.order().status_code, 400)
        self.assertEqual(self.order((self.pen, 0)).status_code, 400)
        self.assertEqual(self.order((self.pen, 1), (self.pen, 1)).status_code, 400)

    def test_cancel_returns_stock_once(self):
        self.client.force_authenticate(self.customer)
        url = f"/api/orders/{self.order((self.pen, 4)).data['id']}/cancel/"
        response = self.client.post(url)
        self.assertEqual(response.data["status"], "cancelled")
        self.assertEqual(self.client.post(url).status_code, 400)
        self.pen.refresh_from_db()
        self.assertEqual(self.pen.stock, 10)

    def test_receipt_only_for_owner(self):
        self.client.force_authenticate(self.customer)
        url = f"/api/orders/{self.order((self.pen, 2)).data['id']}/receipt/"
        response = self.client.get(url)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertIn("JAMI: 6000.00", response.content.decode())
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_deleting_sold_product_hides_it(self):
        self.client.force_authenticate(self.customer)
        self.order((self.pen, 1))
        self.client.force_authenticate(self.seller)
        self.assertEqual(self.client.delete(f"/api/products/{self.pen.pk}/").status_code, 204)
        self.pen.refresh_from_db()
        self.assertFalse(self.pen.is_active)

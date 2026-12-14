"""System tests for the demo shop: seed it, then use it the way a visitor
of the demo server does — only through the HTTP API, with a real login
(no force_authenticate), as the owner and as the seller.
"""

import shutil
import tempfile
from io import StringIO
from uuid import uuid4

from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.shops.management.commands.seed_demo import (
    DEMO_PASSWORD,
    DEMO_PHONE,
    DEMO_SELLER_PHONE,
)

MEDIA = tempfile.mkdtemp(prefix="my-market-seed-system-")


def data(response):
    """Every API answer is wrapped as {"data": ..., "error": ...}."""
    return response.json()["data"]


def rows(response):
    """List endpoints: the page's rows (paginated or not)."""
    body = data(response)
    return body["results"] if isinstance(body, dict) else body


@override_settings(MEDIA_ROOT=MEDIA)
class DemoShopSystemTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def login(self, phone):
        client = APIClient()
        response = client.post(
            "/api/auth/login/", {"phone": phone, "password": DEMO_PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.content)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {data(response)['access']}")
        return client, data(response)["user"]

    # --- logging in -------------------------------------------------------

    def test_owner_and_seller_can_log_in_with_the_published_password(self):
        _, owner = self.login(DEMO_PHONE)
        _, seller = self.login(DEMO_SELLER_PHONE)
        self.assertEqual(owner["role"], "owner")
        self.assertEqual(seller["role"], "seller")

    def test_a_wrong_password_is_refused(self):
        response = APIClient().post(
            "/api/auth/login/",
            {"phone": DEMO_PHONE, "password": "wrong-password"},  # pragma: allowlist secret
            format="json",
        )
        self.assertIn(response.status_code, {400, 401})

    # --- what the owner sees ----------------------------------------------

    def test_product_list_shows_one_hundred_products_with_photos_and_stock(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/products/", {"page_size": 100})
        self.assertEqual(response.status_code, 200)
        body = data(response)
        self.assertEqual(body["count"], 100)
        for product in body["results"]:
            self.assertTrue(product["image"], product["name"])
            self.assertIn("/products/demo/", product["image"])
            self.assertTrue(product["category_name"], product["name"])
            if float(product["stock"]) > 0:
                self.assertGreater(product["price"], 0, product["name"])
            else:  # sold out: nothing on the shelf to price
                self.assertIsNone(product["price"], product["name"])

    def test_categories_are_listed(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/categories/")
        self.assertEqual(response.status_code, 200)
        names = [c["name"] for c in rows(response)]
        self.assertIn("Ichimliklar", names)

    def test_dashboard_has_debt_and_warnings_to_show(self):
        client, _ = self.login(DEMO_PHONE)
        data_ = data(client.get("/api/dashboard/"))
        self.assertIn("today", data_)
        self.assertGreater(data_["total_debt"], 0)
        self.assertGreater(data_["low_stock_count"], 0)

    def test_monthly_report_is_filled_in(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/reports/", {"period": "month"})
        self.assertEqual(response.status_code, 200)
        report = data(response)
        self.assertTrue(report["products"])  # top sellers
        self.assertTrue(report["series"])
        self.assertGreater(report["debt"]["sold"], 0)

    def test_sales_history_is_listed(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/sales/")
        self.assertEqual(response.status_code, 200)
        self.assertGreater(data(response)["count"], 300)

    def test_debt_book_lists_the_customers(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/customers/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(rows(response)), 6)

    def test_low_stock_list_can_be_exported(self):
        client, _ = self.login(DEMO_PHONE)
        response = client.get("/api/reports/low-stock/export/")
        self.assertEqual(response.status_code, 200)

    # --- what the seller can and cannot do ---------------------------------

    def test_seller_sees_products_but_not_the_reports(self):
        client, _ = self.login(DEMO_SELLER_PHONE)
        self.assertEqual(client.get("/api/products/").status_code, 200)
        self.assertEqual(client.get("/api/reports/").status_code, 403)
        self.assertNotIn("today", data(client.get("/api/dashboard/")))

    def test_seller_can_ring_up_a_sale_on_the_demo_stock(self):
        client, _ = self.login(DEMO_SELLER_PHONE)
        products = rows(client.get("/api/products/", {"page_size": 100}))
        product = max(products, key=lambda p: float(p["stock"]))
        before = data(client.get("/api/sales/"))["count"]

        response = client.post(
            "/api/sales/",
            {
                "client_id": str(uuid4()),
                "payment_type": "cash",
                "items": [{"product_id": product["id"], "qty": "1"}],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(data(client.get("/api/sales/"))["count"], before + 1)
        after = data(client.get(f"/api/products/{product['id']}/"))
        self.assertEqual(float(after["stock"]), float(product["stock"]) - 1)

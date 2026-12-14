"""Integration tests for the demo seed: the command run against a real
database together with the catalogue, sales and debt services it uses.

The seed is built once per class (setUpTestData) — it makes ~600 sales.
"""

import shutil
import tempfile
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.db.models import F, Sum
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.catalog.models import Batch, Category, Product
from apps.debt.models import Customer, DebtEntry
from apps.sales.models import Sale, SaleItem
from apps.shops.management.commands.seed_demo import (
    CUSTOMERS,
    DEMO_PASSWORD,
    DEMO_PHONE,
    DEMO_SELLER_PHONE,
    HISTORY_DAYS,
    PERISHABLE,
)
from apps.shops.models import Shop, User

MEDIA = tempfile.mkdtemp(prefix="my-market-seed-integration-")


@override_settings(MEDIA_ROOT=MEDIA)
class SeedDemoIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.output = StringIO()
        call_command("seed_demo", stdout=cls.output)
        cls.owner = User.objects.get(phone=DEMO_PHONE)
        cls.shop = cls.owner.shop
        cls.today = timezone.localdate()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    # --- people -----------------------------------------------------------

    def test_owner_and_seller_have_the_published_credentials(self):
        seller = User.objects.get(phone=DEMO_SELLER_PHONE)
        self.assertEqual(self.owner.role, User.Role.OWNER)
        self.assertEqual(seller.role, User.Role.SELLER)
        self.assertEqual(seller.shop_id, self.shop.id)
        self.assertTrue(self.owner.check_password(DEMO_PASSWORD))
        self.assertTrue(seller.check_password(DEMO_PASSWORD))

    def test_customers_are_created_in_the_shop(self):
        customers = Customer.objects.filter(shop=self.shop)
        self.assertEqual(set(customers.values_list("phone", flat=True)), {p for _, p in CUSTOMERS})

    # --- catalogue --------------------------------------------------------

    def test_products_get_categories_photos_and_barcodes(self):
        products = Product.objects.filter(shop=self.shop)
        self.assertEqual(products.count(), 100)
        self.assertFalse(products.filter(category__isnull=True).exists())
        # Packaged goods are scanned; weighed goods (kg) are picked by name.
        self.assertFalse(
            products.exclude(unit=Product.Unit.KG).filter(barcode__isnull=True).exists()
        )
        self.assertFalse(products.filter(unit=Product.Unit.KG, barcode__isnull=False).exists())
        for product in products:
            self.assertTrue(product.image.name.startswith("products/demo/"))
            self.assertTrue(product.image.storage.exists(product.image.name))
        self.assertGreater(Category.objects.filter(shop=self.shop).count(), 5)

    def test_every_product_was_delivered_twice_with_a_profit_margin(self):
        for product in Product.objects.filter(shop=self.shop):
            batches = list(product.batches.all())
            self.assertEqual(len(batches), 2, product.name)
            for batch in batches:
                self.assertLess(batch.cost_price, batch.sale_price, product.name)
                self.assertEqual(batch.sale_price - batch.cost_price, product.markup_amount)

    def test_deliveries_are_dated_in_the_past(self):
        start = self.today - timedelta(days=HISTORY_DAYS)
        dates = {timezone.localdate(b.received_at) for b in Batch.objects.filter(shop=self.shop)}
        self.assertEqual(len(dates), 2)
        self.assertEqual(min(dates), start - timedelta(days=5))
        self.assertEqual(max(dates), start + timedelta(days=HISTORY_DAYS // 2))

    def test_only_perishables_have_expiry_dates(self):
        dated = Batch.objects.filter(shop=self.shop, expires_at__isnull=False)
        self.assertTrue(dated.exists())
        self.assertFalse(dated.exclude(product__category__name__in=PERISHABLE).exists())

    # --- stock ------------------------------------------------------------

    def test_stock_left_equals_delivered_minus_sold(self):
        for product in Product.objects.filter(shop=self.shop):
            delivered = product.batches.aggregate(s=Sum("qty_initial"))["s"]
            remaining = product.batches.aggregate(s=Sum("qty_remaining"))["s"]
            sold = SaleItem.objects.filter(product=product).aggregate(s=Sum("qty"))["s"] or 0
            self.assertEqual(delivered - remaining, sold, product.name)
        self.assertFalse(Batch.objects.filter(shop=self.shop, qty_remaining__lt=0).exists())
        self.assertFalse(
            Batch.objects.filter(shop=self.shop, qty_remaining__gt=F("qty_initial")).exists()
        )

    def test_some_products_end_the_month_low_on_stock(self):
        from apps.reports.services import low_stock_products

        low = low_stock_products(self.shop).count()
        self.assertGreater(low, 0)
        self.assertLess(low, 50)  # a warning list, not the whole shop

    # --- sales ------------------------------------------------------------

    def test_sales_are_spread_over_the_month_inside_opening_hours(self):
        sales = Sale.objects.filter(shop=self.shop)
        start = self.today - timedelta(days=HISTORY_DAYS)
        days = {timezone.localdate(s.sold_at) for s in sales}
        self.assertGreaterEqual(len(days), HISTORY_DAYS)
        self.assertGreaterEqual(min(days), start)
        self.assertLessEqual(max(days), self.today)
        now = timezone.now()
        for sale in sales:
            self.assertLessEqual(sale.sold_at, now)
            self.assertTrue(8 <= timezone.localtime(sale.sold_at).hour <= 21)

    def test_sale_totals_match_their_lines(self):
        for sale in Sale.objects.filter(shop=self.shop).prefetch_related("items")[:200]:
            lines = sum(item.line_total for item in sale.items.all())
            self.assertEqual(sale.total, lines, sale.pk)

    def test_both_staff_members_sell(self):
        sellers = set(Sale.objects.filter(shop=self.shop).values_list("sold_by__phone", flat=True))
        self.assertEqual(sellers, {DEMO_PHONE, DEMO_SELLER_PHONE})

    def test_cash_is_the_most_common_payment(self):
        sales = Sale.objects.filter(shop=self.shop)
        cash = sales.filter(payment_type=Sale.PaymentType.CASH).count()
        card = sales.filter(payment_type=Sale.PaymentType.CARD).count()
        debt = sales.filter(payment_type=Sale.PaymentType.DEBT).count()
        self.assertGreater(cash, card)
        self.assertGreater(card, debt)
        self.assertGreater(debt, 0)

    # --- debt book --------------------------------------------------------

    def test_every_debt_sale_has_one_ledger_entry_with_a_due_date(self):
        debt_sales = Sale.objects.filter(shop=self.shop, payment_type=Sale.PaymentType.DEBT)
        for sale in debt_sales:
            entries = DebtEntry.objects.filter(sale=sale)
            self.assertEqual(entries.count(), 1, sale.pk)
            entry = entries.get()
            self.assertEqual(entry.amount, sale.total)
            self.assertEqual(entry.due_date, timezone.localdate(sale.sold_at) + timedelta(days=14))

    def test_payments_never_exceed_what_was_owed(self):
        for customer in Customer.objects.filter(shop=self.shop):
            ledger = sum(customer.entries.values_list("amount", flat=True))
            self.assertEqual(customer.debt_balance, ledger, customer.full_name)
            self.assertGreaterEqual(customer.debt_balance, 0, customer.full_name)

    # --- re-runs ----------------------------------------------------------

    def test_second_run_changes_nothing(self):
        counts = (Shop.objects.count(), Product.objects.count(), Sale.objects.count())
        out = StringIO()
        call_command("seed_demo", stdout=out)
        self.assertIn("allaqachon mavjud", out.getvalue())
        self.assertEqual(
            (Shop.objects.count(), Product.objects.count(), Sale.objects.count()), counts
        )

    def test_summary_is_printed(self):
        text = self.output.getvalue()
        self.assertIn("100 ta mahsulot", text)
        self.assertIn(DEMO_PHONE, text)
        self.assertIn(DEMO_SELLER_PHONE, text)

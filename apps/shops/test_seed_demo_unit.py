"""Unit tests for the demo seed (apps/shops/management/commands/seed_demo.py).

Each piece is checked on its own, without running the whole command: the
price/time helpers, the photo copy, and the shipped catalogue file that
the command reads (products.json + images/).
"""

import json
import random
import shutil
import tempfile
from datetime import date
from pathlib import Path

from django.core.files.storage import default_storage
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from apps.catalog.models import Product
from apps.shops.management.commands import seed_demo
from apps.shops.management.commands.seed_demo import (
    CATALOG_DIR,
    _aware,
    _cost,
    _image,
    _opening_hours_moment,
)


class CostTests(SimpleTestCase):
    def test_cost_is_about_eighty_percent_rounded_down_to_hundreds(self):
        self.assertEqual(_cost(7000), 5600)
        self.assertEqual(_cost(4500), 3600)
        self.assertEqual(_cost(12_350), 9800)  # 9880 -> 9800

    def test_cost_never_drops_below_one_hundred(self):
        self.assertEqual(_cost(100), 100)
        self.assertEqual(_cost(50), 100)

    def test_cost_is_always_a_whole_hundred_and_below_the_price(self):
        for price in range(1000, 200_001, 777):
            cost = _cost(price)
            self.assertEqual(cost % 100, 0, price)
            self.assertLess(cost, price, price)


class TimeHelperTests(SimpleTestCase):
    def test_aware_is_in_shop_time(self):
        moment = _aware(date(2026, 11, 2), 9, 30, 15)
        self.assertTrue(timezone.is_aware(moment))
        local = timezone.localtime(moment)
        self.assertEqual(
            (local.date(), local.hour, local.minute, local.second), (date(2026, 11, 2), 9, 30, 15)
        )

    def test_opening_hours_moment_stays_within_opening_hours(self):
        rng = random.Random(1)
        day = date(2026, 11, 2)
        for _ in range(2000):
            local = timezone.localtime(_opening_hours_moment(day, rng))
            self.assertEqual(local.date(), day)
            self.assertGreaterEqual(local.hour, 8)
            self.assertLessEqual(local.hour, 21)

    def test_evenings_are_busier_than_mornings(self):
        rng = random.Random(2)
        hours = [
            timezone.localtime(_opening_hours_moment(date(2026, 11, 2), rng)).hour
            for _ in range(5000)
        ]
        self.assertGreater(hours.count(18), hours.count(8))

    def test_same_seed_gives_the_same_moments(self):
        day = date(2026, 11, 2)
        a, b = random.Random(7), random.Random(7)
        self.assertEqual(
            [_opening_hours_moment(day, a) for _ in range(50)],
            [_opening_hours_moment(day, b) for _ in range(50)],
        )


class ImageCopyTests(SimpleTestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp(prefix="my-market-seed-unit-")
        self.addCleanup(shutil.rmtree, self.media, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media)
        override.enable()
        self.addCleanup(override.disable)

    def test_photo_is_copied_into_media_once(self):
        name = sorted((CATALOG_DIR / "images").iterdir())[0].name

        first = _image(name)
        second = _image(name)

        self.assertEqual(first, f"products/demo/{name}")
        self.assertEqual(second, first)  # no "_abc123" duplicate on a re-run
        self.assertTrue(default_storage.exists(first))
        self.assertEqual(len(list(Path(self.media, "products", "demo").iterdir())), 1)
        self.assertEqual(
            Path(self.media, first).read_bytes(),
            (CATALOG_DIR / "images" / name).read_bytes(),
        )


class CatalogueFileTests(SimpleTestCase):
    """products.json is data the command trusts blindly — check it here."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.entries = json.loads((CATALOG_DIR / "products.json").read_text(encoding="utf-8"))

    def test_there_are_exactly_one_hundred_products(self):
        self.assertEqual(len(self.entries), 100)

    def test_every_entry_has_the_fields_the_command_reads(self):
        required = {"name", "barcode", "category", "unit", "price", "image", "source", "license"}
        for entry in self.entries:
            self.assertLessEqual(required, entry.keys(), entry.get("name"))
            self.assertTrue(entry["name"].strip())
            self.assertTrue(entry["category"].strip())

    def test_units_are_real_product_units(self):
        units = {choice for choice, _ in Product.Unit.choices}
        for entry in self.entries:
            self.assertIn(entry["unit"], units, entry["name"])

    def test_prices_are_positive_whole_sums(self):
        for entry in self.entries:
            self.assertIsInstance(entry["price"], int, entry["name"])
            self.assertGreater(entry["price"], 0, entry["name"])

    def test_barcodes_and_names_are_unique(self):
        barcodes = [e["barcode"] for e in self.entries if e["barcode"]]
        names = [e["name"] for e in self.entries]
        self.assertEqual(len(set(barcodes)), len(barcodes))
        self.assertEqual(len(set(names)), len(names))

    def test_packaged_goods_have_a_barcode_and_weighed_goods_do_not(self):
        for entry in self.entries:
            if entry["unit"] == Product.Unit.KG:
                self.assertIsNone(entry["barcode"], entry["name"])  # weighed at the till
            else:
                self.assertRegex(entry["barcode"], r"^\d{8,14}$", entry["name"])

    def test_every_image_exists_and_is_a_jpeg(self):
        images = CATALOG_DIR / "images"
        for entry in self.entries:
            path = images / entry["image"]
            self.assertTrue(path.is_file(), entry["image"])
            self.assertEqual(path.read_bytes()[:3], b"\xff\xd8\xff", entry["image"])

    def test_no_unused_images_are_shipped(self):
        used = {e["image"] for e in self.entries}
        shipped = {p.name for p in (CATALOG_DIR / "images").iterdir()}
        self.assertEqual(shipped, used)

    def test_every_source_is_credited_in_attribution(self):
        attribution = (CATALOG_DIR / "ATTRIBUTION.md").read_text(encoding="utf-8")
        for entry in self.entries:
            self.assertTrue(entry["source"].startswith("https://"), entry["name"])
            self.assertTrue(entry["license"].strip(), entry["name"])
        self.assertIn("Open Food Facts", attribution)

    def test_perishable_categories_exist_in_the_catalogue(self):
        categories = {e["category"] for e in self.entries}
        self.assertLessEqual(seed_demo.PERISHABLE, categories)

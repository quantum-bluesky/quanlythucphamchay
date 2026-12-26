import tempfile
import unittest
from pathlib import Path

from qltpchay.store import InventoryStore


class Issue186GiftAndAdjustmentDateTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.store = InventoryStore(self.db_path)
        self.prod = self.store.create_product(
            name="Bánh khúc test 186",
            category="Đồ chay",
            unit="cái",
            price=6000,
            sale_price=8000,
        )
        self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": self.prod["id"], "quantity_delta": 20}],
            reason="Nạp tồn test",
            actor="masteradmin",
        )

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_quick_sale_allow_zero_price_preserves_0_for_gift_and_keeps_default_when_false(self):
        gift_res = self.store.create_quick_sale(
            customer_name="Cô Nga Test",
            document_date="2026-12-22",
            note="Biếu cô Nga",
            items=[{"product_id": self.prod["id"], "quantity": 3, "unit_price": 0, "is_gift": True}],
            final_status="completed",
            mark_paid=True,
            actor_username="masteradmin",
            allow_zero_price=True,
        )
        self.assertEqual(gift_res["cart"]["items"][0]["unitPrice"], 0.0)

        public_res = self.store.create_quick_sale(
            customer_name="Khách Online Test",
            items=[{"product_id": self.prod["id"], "quantity": 2, "unit_price": 0}],
            final_status="committed",
            actor_username="",
            allow_zero_price=False,
        )
        self.assertEqual(public_res["cart"]["items"][0]["unitPrice"], 8000.0)

    def test_inventory_adjustment_supports_document_date_and_internal_use_type(self):
        receipt = self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": self.prod["id"], "quantity_delta": -5}],
            reason="Nhà dùng hết bánh khúc",
            actor="masteradmin",
            document_date="2026-12-22",
            adjustment_type="internal_use",
        )
        self.assertTrue(receipt["receipt_code"].startswith("ND-"))
        self.assertEqual(receipt["receipt_type"], "inventory_adjustment")
        self.assertEqual(receipt["source_type"], "internal_use")
        self.assertTrue(str(receipt["created_at"]).startswith("2026-12-22"))


if __name__ == "__main__":
    unittest.main()

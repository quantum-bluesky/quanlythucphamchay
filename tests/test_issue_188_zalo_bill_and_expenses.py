import tempfile
import unittest
from pathlib import Path

from qltpchay.store import InventoryStore


class Issue188ZaloBillAndExpensesTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.store = InventoryStore(self.db_path)
        self.prod = self.store.create_product(
            name="Bánh giò test 188",
            category="Đồ chay",
            unit="cái",
            price=14000,
            sale_price=15000,
        )
        self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": self.prod["id"], "quantity_delta": 10}],
            reason="Nạp tồn test",
            actor="masteradmin",
        )

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_operating_expenses_and_zalo_bill(self):
        sale = self.store.create_quick_sale(
            customer_name="Hằng hoa test",
            items=[{"product_id": self.prod["id"], "quantity": 3, "unit_price": 15000}],
            discount_amount=5000,
            final_status="completed",
            mark_paid=True,
            actor_username="masteradmin",
        )
        cart_id = sale["cart"]["id"]
        bill = self.store.format_zalo_bill(cart_id)
        self.assertEqual(bill["total_amount"], 40000.0)
        self.assertIn("Hằng hoa test", bill["bill_text"])
        self.assertIn("40,000đ", bill["bill_text"])
        self.assertIn("Đã thanh toán", bill["bill_text"])

        exp = self.store.create_operating_expense(
            category="ship",
            amount=15000,
            expense_date="2026-12-22",
            note="Ship ngõ Gốc Đề",
            related_order_code=bill["order_code"],
            actor="masteradmin",
        )
        self.assertEqual(exp["amount"], 15000.0)
        summary = self.store.get_net_profit_summary(date_from="2026-12-22", date_to="2026-12-22")
        self.assertEqual(summary["total_expenses"], 15000.0)
        self.assertEqual(summary["expense_count"], 1)

        self.store.delete_operating_expense(exp["id"], actor="masteradmin")
        self.assertEqual(self.store.list_operating_expenses(), [])


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from qltpchay.store import InventoryStore


class Issue189ExpiryStocktakeUnitSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.store = InventoryStore(self.db_path)
        self.prod = self.store.create_product(
            name="Bánh khúc lứt test 189",
            category="Đồ chay",
            unit="Cái",
            price=6000,
            sale_price=12000,
        )

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_import_syncs_unit_conversions_and_expiry_and_stocktake(self):
        # 1. Import product with unit_conversions
        res = self.store.import_master_data(
            "products",
            [
                {
                    "name": "Bánh khúc lứt test 189",
                    "category": "Đồ chay",
                    "unit": "Cái",
                    "price": 6000,
                    "sale_price": 12000,
                    "unit_conversions": [
                        {"from_unit": "Set", "conversion_factor": 6, "price": 65000, "sale_price": 70000}
                    ],
                }
            ],
            actor="masteradmin",
        )
        self.assertEqual(res["updated"], 1)
        exported = self.store.export_master_data("products")["records"]
        prod_exp = next(r for r in exported if r["name"] == "Bánh khúc lứt test 189")
        self.assertEqual(len(prod_exp["unit_conversions"]), 1)
        self.assertEqual(prod_exp["unit_conversions"][0]["from_unit"], "Set")
        self.assertEqual(prod_exp["unit_conversions"][0]["conversion_factor"], 6.0)

        # 2. Nhập lô sắp hết hạn (sau 3 ngày) -> kiểm tra cảnh báo HSD
        soon_date = (datetime.now().date() + timedelta(days=3)).isoformat()
        self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": self.prod["id"], "quantity_delta": 10, "batch_code": "LOT-SOON", "expiry_date": soon_date}],
            reason="Nhập lô test HSD",
            actor="masteradmin",
        )
        alerts = self.store.get_expiring_batches(within_days=7)
        self.assertEqual(alerts["total_alerts"], 1)
        self.assertEqual(alerts["expiring_soon"][0]["batch_code"], "LOT-SOON")

        # 3. Kiểm kê theo đợt: tồn hệ thống 10, thực tế còn 7 -> tự trừ -3
        st_res = self.store.create_batch_stocktake_receipt(
            items=[{"product_id": self.prod["id"], "actual_quantity": 7}],
            reason="Kiểm kê cuối ngày",
            actor="masteradmin",
            document_date="2026-12-22",
        )
        self.assertFalse(st_res["skipped_all"])
        self.assertEqual(st_res["receipt"]["total_out_quantity"], 3.0)
        updated_prod = self.store.get_product_by_id(self.prod["id"])
        self.assertEqual(updated_prod["current_stock"], 7.0)


if __name__ == "__main__":
    unittest.main()

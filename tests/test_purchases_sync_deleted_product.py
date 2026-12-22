import tempfile
import unittest
from pathlib import Path

from qltpchay.store import InventoryStore


class PurchasesSyncDeletedProductTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "inventory.db"
        self.store = InventoryStore(self.db_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_save_sync_state_allows_historical_paid_purchase_with_soft_deleted_product(self) -> None:
        deleted_prod = self.store.create_product(
            name="Nấm hầu thủ cũ",
            category="Đồ chay",
            unit="gói",
            price=50000,
            sale_price=60000,
            actor="masteradmin",
        )
        active_prod = self.store.create_product(
            name="Bánh khúc lứt",
            category="Đồ chay",
            unit="Cái",
            price=6000,
            sale_price=12000,
            actor="masteradmin",
        )

        # Tạo phiếu nhập lịch sử đã thanh toán cho sản phẩm sắp xóa mềm
        paid_res = self.store.create_quick_purchase(
            supplier_name="NCC Test",
            items=[{"product_id": deleted_prod["id"], "quantity": 1, "unit_price": 50000}],
            final_status="received",
            mark_paid=True,
            actor_username="masteradmin",
            actor_role="admin",
        )
        self.assertEqual(paid_res["purchase"]["status"], "paid")

        # Giảm tồn về 0 rồi xóa mềm sản phẩm cũ
        self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": deleted_prod["id"], "quantity_delta": -1}],
            reason="Gộp sản phẩm trùng",
            actor="masteradmin",
        )
        self.store.delete_product(deleted_prod["id"], actor="masteradmin")

        # Tạo một phiếu chờ nhập (ordered) mới cho sản phẩm đang hoạt động
        ordered_res = self.store.create_quick_purchase(
            supplier_name="NCC Test",
            items=[{"product_id": active_prod["id"], "quantity": 15, "unit_price": 6000}],
            final_status="ordered",
            actor_username="masteradmin",
            actor_role="admin",
        )
        ordered_id = ordered_res["purchase"]["id"]

        # Sửa phiếu ordered qua save_sync_state (giống thao tác trên UI web) phải thành công
        state = self.store.get_sync_state()
        purchases = state["purchases"]
        for p in purchases:
            if p["id"] == ordered_id:
                p["items"][0]["quantity"] = 20
                p["items"][0]["inputQuantity"] = 20

        saved = self.store.save_sync_state({"purchases": purchases})
        updated_ordered = next(p for p in saved["purchases"] if p["id"] == ordered_id)
        self.assertEqual(updated_ordered["items"][0]["quantity"], 20.0)


if __name__ == "__main__":
    unittest.main()

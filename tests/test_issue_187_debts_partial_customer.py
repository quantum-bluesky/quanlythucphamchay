import tempfile
import unittest
from pathlib import Path

from qltpchay.store import InventoryStore


class Issue187DebtsPartialCustomerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.store = InventoryStore(self.db_path)
        self.prod = self.store.create_product(
            name="Chả quế test 187",
            category="Đồ chay",
            unit="gói",
            price=40000,
            sale_price=50000,
        )

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_partial_payments_and_debt_summary_and_update_customer(self):
        # 1. Nhập hàng 2 gói (80,000đ) từ NCC Test, thanh toán từng phần 30,000đ
        pu_res = self.store.create_quick_purchase(
            supplier_name="NCC Test 187",
            items=[{"product_id": self.prod["id"], "quantity": 2, "unit_price": 40000}],
            final_status="received",
            actor_username="masteradmin",
            actor_role="admin",
        )
        pu_id = pu_res["purchase"]["id"]
        p1 = self.store.update_purchase_payment(pu_id, paid_amount=30000, actor_username="masteradmin")
        self.assertEqual(p1["purchase"]["status"], "received")
        self.assertEqual(p1["purchase"]["paidAmount"], 30000.0)

        # 2. Xuất bán 2 gói (100,000đ) cho khách, thanh toán từng phần 40,000đ
        sale_res = self.store.create_quick_sale(
            customer_name="Cô Nga Test 187",
            items=[{"product_id": self.prod["id"], "quantity": 2, "unit_price": 50000}],
            final_status="completed",
            actor_username="masteradmin",
        )
        cart_id = sale_res["cart"]["id"]
        cust_id = sale_res["cart"]["customerId"]
        c1 = self.store.update_cart_payment(
            cart_id,
            payment_status="partial",
            paid_amount=40000,
            actor_username="masteradmin",
        )
        self.assertEqual(c1["cart"]["paymentStatus"], "partial")
        self.assertEqual(c1["cart"]["paidAmount"], 40000.0)

        # 3. Kiểm tra tổng hợp công nợ
        debts = self.store.get_debt_summary()
        self.assertEqual(debts["total_receivable"], 60000.0)
        self.assertEqual(debts["total_payable"], 50000.0)
        self.assertEqual(debts["customer_debts"][0]["customer_name"], "Cô Nga Test 187")
        self.assertEqual(debts["supplier_debts"][0]["supplier_name"], "NCC Test 187")

        # 4. Thanh toán nốt phần còn lại
        c2 = self.store.update_cart_payment(cart_id, payment_status="paid", actor_username="masteradmin")
        self.assertEqual(c2["cart"]["paymentStatus"], "paid")
        self.assertEqual(c2["cart"]["paidAmount"], 100000.0)

        p2 = self.store.update_purchase_payment(pu_id, paid_amount=50000, actor_username="masteradmin")
        self.assertEqual(p2["purchase"]["status"], "paid")
        self.assertEqual(p2["purchase"]["paidAmount"], 80000.0)

        debts_after = self.store.get_debt_summary()
        self.assertEqual(debts_after["total_receivable"], 0.0)
        self.assertEqual(debts_after["total_payable"], 0.0)

        # 5. Sửa nhanh thông tin khách hàng
        cust_res = self.store.update_customer(
            cust_id,
            address="ngõ 44 Bùi Ngọc Dương",
            phone="0988111222",
            actor="masteradmin",
        )
        self.assertEqual(cust_res["customer"]["address"], "ngõ 44 Bùi Ngọc Dương")
        self.assertEqual(cust_res["customer"]["phone"], "0988111222")


if __name__ == "__main__":
    unittest.main()

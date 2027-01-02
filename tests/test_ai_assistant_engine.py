import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from qltpchay.ai_assistant import (
    AI_ASSISTANT_PERMISSION,
    validate_ai_images,
)
from qltpchay.config import load_system_config, save_system_config
from qltpchay.flask_app import create_app
from qltpchay.store import InventoryStore


class AiAssistantEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.db_path = self.root / "test_ai_engine.db"
        self.config_path = self.root / "system_config.json"
        self.store = InventoryStore(self.db_path)

        prod = self.store.create_product(
            name="Giò nấm",
            category="Giò chay",
            unit="kg",
            price=70000,
            sale_price=90000,
            actor="masteradmin",
        )
        self.prod_id = int(prod["id"])
        self.store.create_inventory_adjustment_receipt(
            items=[{"product_id": self.prod_id, "quantity_delta": 10}],
            reason="Seed tồn kho test AI",
            actor="masteradmin",
        )

        self.config = {
            "version": "4.6.3",
            "admin_path": "/admin",
            "server": {"host": "127.0.0.1", "port": 8000},
            "EnableLogin": True,
            "EnableMultiuserConflictCheck": False,
            "EnableAdminLockedEdit": False,
            "session_timeout_minutes": 360,
            "admin_session_timeout_minutes": 30,
            "admin": {"username": "masteradmin", "password": "admin-password"},
            "users": [
                {"username": "staff_ai", "password": "staff-password", "permissions": [AI_ASSISTANT_PERMISSION]},
                {"username": "staff_no_ai", "password": "staff-password", "permissions": []},
            ],
            "ai": {
                "enabled": True,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-2.5-flash",
                "api_key": "mock-gemini-key",
                "timeout_seconds": 30,
                "max_actions_per_request": 10,
            },
            "debug": {"sync_state": False, "file_logging": False, "log_level": "INFO"},
            "pagination": {"items_per_page": 10, "documents_per_page": 10},
            "config_path": str(self.config_path),
        }
        save_system_config(self.config, config_path=self.config_path)
        loaded = load_system_config(self.config_path)
        loaded["config_path"] = str(self.config_path)
        loaded["asset_versions_path"] = str(self.root / "js_asset_versions.json")
        self.app = create_app(database_path=self.db_path, store=self.store, system_config=loaded)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_image_validation_checks_magic_bytes_and_limit(self) -> None:
        fake_png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32).decode("ascii")
        valid = validate_ai_images([{"mime_type": "image/png", "data_base64": fake_png}])
        self.assertEqual(len(valid), 1)
        self.assertEqual(valid[0]["mime_type"], "image/png")

        # Reject fake text claiming to be PNG
        bad_payload = base64.b64encode(b"<html>not an image</html>").decode("ascii")
        with self.assertRaises(ValueError):
            validate_ai_images([{"mime_type": "image/png", "data_base64": bad_payload}])

        # Reject more than 3 images
        with self.assertRaises(ValueError):
            validate_ai_images([{"mime_type": "image/png", "data_base64": fake_png}] * 4)

    def test_user_without_ai_permission_gets_403(self) -> None:
        client = self.app.test_client()
        client.post("/api/session/login", json={"username": "staff_no_ai", "password": "staff-password"})
        res = client.post("/api/ai/plan", json={"prompt": "Kiểm tra tồn kho"})
        self.assertEqual(res.status_code, 403)
        self.assertEqual(client.get("/api/ai/history").status_code, 403)

    @patch("qltpchay.flask_app.request_ai_action_plan")
    def test_two_step_plan_and_execute_quick_sale_with_replay_protection(self, mock_planner) -> None:
        mock_planner.return_value = {
            "reply": "Đề xuất xuất 1 kg Giò nấm giá 80,000đ cho Cháu Ngân (đã thanh toán).",
            "actions": [
                {
                    "type": "create_quick_sale",
                    "customer_name": "Cháu Ngân",
                    "document_date": "2026-12-30",
                    "note": "Test AI",
                    "final_status": "completed",
                    "mark_paid": True,
                    "payment_method": "cash",
                    "allow_zero_price": False,
                    "items": [
                        {
                            "product_id": self.prod_id,
                            "product_name": "Giò nấm",
                            "quantity": 1,
                            "input_quantity": 1,
                            "input_unit": "kg",
                            "conversion_factor": 1,
                            "unit_price": 80000,
                        }
                    ],
                }
            ],
        }
        client = self.app.test_client()
        client.post("/api/session/login", json={"username": "staff_ai", "password": "staff-password"})

        # Step 1: Plan only -> stock must NOT change yet!
        plan_res = client.post("/api/ai/plan", json={"prompt": "Xuất cháu Ngân 1kg giò nấm 80k đã thanh toán"})
        self.assertEqual(plan_res.status_code, 200, plan_res.get_data(as_text=True))
        plan_data = plan_res.get_json()
        self.assertTrue(plan_data["can_execute"])
        plan_id = plan_data["plan_id"]
        stock_before = self.store.get_products()[0]["current_stock"]
        self.assertEqual(stock_before, 10.0)

        # Step 2: Execute -> stock decreases to 9.0
        exec_res = client.post("/api/ai/execute", json={"plan_id": plan_id})
        self.assertEqual(exec_res.status_code, 200, exec_res.get_data(as_text=True))
        stock_after = self.store.get_products()[0]["current_stock"]
        self.assertEqual(stock_after, 9.0)

        # Step 3: Replay attempt must fail
        replay_res = client.post("/api/ai/execute", json={"plan_id": plan_id})
        self.assertEqual(replay_res.status_code, 400)

        # History contains the executed log
        hist_res = client.get("/api/ai/history")
        self.assertEqual(hist_res.status_code, 200)
        self.assertEqual(hist_res.get_json()["history"][0]["status"], "executed")

    @patch("qltpchay.flask_app.request_ai_action_plan")
    def test_rbac_blocks_inventory_adjustment_and_disallowed_actions_for_normal_user(self, mock_planner) -> None:
        mock_planner.return_value = {
            "reply": "Đề xuất điều chỉnh tồn và hành động lạ.",
            "actions": [
                {
                    "type": "drop_database",
                    "target": "all",
                },
                {
                    "type": "create_inventory_adjustment",
                    "adjustment_type": "internal_use",
                    "reason": "Nhà dùng",
                    "items": [{"product_id": self.prod_id, "product_name": "Giò nấm", "quantity_delta": -1}],
                },
            ],
        }
        client = self.app.test_client()
        client.post("/api/session/login", json={"username": "staff_ai", "password": "staff-password"})

        plan_res = client.post("/api/ai/plan", json={"prompt": "Nhà dùng 1kg giò nấm"})
        self.assertEqual(plan_res.status_code, 200)
        data = plan_res.get_json()
        # drop_database stripped out; create_inventory_adjustment blocked due to missing inventory_adjust_manage
        self.assertEqual(len(data["actions"]), 1)
        self.assertFalse(data["actions"][0]["allowed"])
        self.assertFalse(data["can_execute"])

        # Attempting to force execute must be rejected with 400
        exec_res = client.post("/api/ai/execute", json={"plan_id": data["plan_id"]})
        self.assertEqual(exec_res.status_code, 400)
        self.assertEqual(self.store.get_products()[0]["current_stock"], 10.0)


if __name__ == "__main__":
    unittest.main()

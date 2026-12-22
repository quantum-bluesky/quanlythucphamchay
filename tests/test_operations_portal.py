import tempfile
import unittest
from pathlib import Path

from qltpchay.config import load_system_config
from qltpchay.flask_app import create_app
from qltpchay.store import InventoryStore


class OperationsPortalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "inventory.db"
        self.store = InventoryStore(self.db_path)
        self.store.create_product(
            name="Chả quế",
            category="Đồ chay",
            unit="gói",
            price=40000,
            sale_price=45000,
            actor="masteradmin",
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_preview_classifies_new_update_and_risk_flags(self) -> None:
        preview = self.store.preview_operations_batch([
            {
                "name": "Chả quế",
                "unit": "gói",
                "price": 60000,
                "sale_price": 50000,
            },
            {
                "name": "Bánh bao chay (có nhân)",
                "unit": "dây",
                "price": 45000,
                "sale_price": 55000,
                "category": "Đồ chay đông lạnh",
            },
            {
                "name": "",
                "unit": "gói",
                "price": 10000,
            },
        ])
        self.assertEqual(preview["total_input"], 3)
        self.assertEqual(preview["new_count"], 1)
        self.assertEqual(preview["update_count"], 1)
        self.assertEqual(preview["skip_count"], 1)
        self.assertGreaterEqual(preview["warning_count"], 3)
        actions = [item["action"] for item in preview["items"]]
        self.assertEqual(actions, ["update", "new", "skip"])

    def test_commit_and_history_persist_products_and_logs(self) -> None:
        committed = self.store.commit_operations_batch(
            [
                {
                    "name": "Chả quế",
                    "unit": "gói",
                    "price": 42000,
                    "sale_price": 48000,
                    "category": "Đồ chay",
                },
                {
                    "name": "Hạt đậu gà (500g)",
                    "unit": "gói",
                    "price": 28000,
                    "sale_price": 35000,
                    "category": "Đồ chay khô",
                },
            ],
            actor="masteradmin",
            note="Test batch Pha 2",
        )
        self.assertTrue(committed["batch_code"].startswith("OP-"))
        self.assertEqual(committed["result"]["created"], 1)
        self.assertEqual(committed["result"]["updated"], 1)

        history = self.store.list_operations_batch_history(limit=10)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["batch_code"], committed["batch_code"])
        self.assertEqual(history[0]["note"], "Test batch Pha 2")
        self.assertEqual(history[0]["created_count"], 1)
        self.assertEqual(history[0]["updated_count"], 1)

    def test_flask_operations_endpoints_require_admin_and_support_preview_commit_history(self) -> None:
        config = load_system_config()
        config["EnableLogin"] = True
        config["admin"] = {"username": "masteradmin", "password": "test-admin-password"}
        manifest_path = Path(self.temp_dir.name) / "manifest.json"
        manifest_path.write_text("{}", encoding="utf-8")
        images_dir = Path(self.temp_dir.name) / "images"
        images_dir.mkdir(parents=True, exist_ok=True)
        config["asset_versions_path"] = str(manifest_path)
        config["config_path"] = str(Path(self.temp_dir.name) / "config.json")
        config["image_root"] = str(images_dir)
        app = create_app(
            database_path=self.db_path,
            system_config=config,
            testing=True,
        )
        client = app.test_client()

        unauth = client.post("/api/admin/operations/preview", json={"records": [{"name": "Test"}]})
        self.assertEqual(unauth.status_code, 401)

        login = client.post(
            "/api/admin/login",
            json={"username": "masteradmin", "password": "test-admin-password"},
        )
        self.assertEqual(login.status_code, 200)

        preview_res = client.post(
            "/api/admin/operations/preview",
            json={
                "operation_type": "products",
                "format": "json",
                "records": [{"name": "Đậu hũ non", "unit": "hộp", "price": 12000, "sale_price": 18000}],
            },
        )
        self.assertEqual(preview_res.status_code, 200)
        self.assertEqual(preview_res.get_json()["new_count"], 1)

        commit_res = client.post(
            "/api/admin/operations/commit",
            json={
                "operation_type": "products",
                "format": "json",
                "note": "Flask test batch",
                "records": [{"name": "Đậu hũ non", "unit": "hộp", "price": 12000, "sale_price": 18000}],
            },
        )
        self.assertEqual(commit_res.status_code, 200)
        self.assertEqual(commit_res.get_json()["result"]["created"], 1)

        hist_res = client.get("/api/admin/operations/history?limit=5")
        self.assertEqual(hist_res.status_code, 200)
        self.assertEqual(len(hist_res.get_json()["history"]), 1)


if __name__ == "__main__":
    unittest.main()

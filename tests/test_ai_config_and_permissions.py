import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from qltpchay.ai_assistant import (
    AI_ASSISTANT_PERMISSION,
    public_ai_config,
    validate_ai_base_url,
)
from qltpchay.config import load_system_config, save_system_config
from qltpchay.flask_app import create_app
from qltpchay.store import InventoryStore


class AiConfigAndPermissionsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.db_path = self.root / "test_ai.db"
        self.config_path = self.root / "system_config.json"
        self.store = InventoryStore(self.db_path)
        self.config = {
            "version": "4.6.2",
            "admin_path": "/admin",
            "server": {"host": "127.0.0.1", "port": 8000},
            "EnableLogin": True,
            "EnableMultiuserConflictCheck": False,
            "EnableAdminLockedEdit": False,
            "session_timeout_minutes": 360,
            "admin_session_timeout_minutes": 30,
            "admin": {"username": "masteradmin", "password": "admin-secret-password"},
            "users": [
                {"username": "staff1", "password": "staff1-password", "permissions": []},
                {"username": "staff2", "password": "staff2-password", "permissions": ["inventory_adjust_manage"]},
            ],
            "debug": {"sync_state": False, "file_logging": False, "log_level": "INFO"},
            "pagination": {"items_per_page": 10, "documents_per_page": 10},
            "config_path": str(self.config_path),
        }
        save_system_config(self.config, config_path=self.config_path)
        loaded = load_system_config(self.config_path)
        loaded["config_path"] = str(self.config_path)
        loaded["asset_versions_path"] = str(self.root / "js_asset_versions.json")
        self.app = create_app(database_path=self.db_path, store=self.store, system_config=loaded)
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _login(self, username: str, password: str):
        resp = self.client.post("/api/session/login", json={"username": username, "password": password})
        self.assertEqual(resp.status_code, 200, resp.get_data(as_text=True))
        return resp

    def test_ssrf_url_validation(self) -> None:
        self.assertEqual(
            validate_ai_base_url("https://generativelanguage.googleapis.com/v1beta/"),
            "https://generativelanguage.googleapis.com/v1beta",
        )
        for bad_url in [
            "",
            "http://generativelanguage.googleapis.com/v1beta",
            "https://169.254.169.254/latest/meta-data",
            "https://127.0.0.1:11434/v1",
            "https://user:pass@example.com/v1",
            "file:///etc/passwd",
        ]:
            with self.assertRaises(ValueError, msg=f"Should reject {bad_url}"):
                validate_ai_base_url(bad_url)

    def test_non_admin_cannot_access_ai_config_or_user_permissions(self) -> None:
        # Unauthenticated
        self.assertEqual(self.client.get("/api/admin/ai-config").status_code, 401)
        # Normal user
        self._login("staff1", "staff1-password")
        self.assertIn(self.client.get("/api/admin/ai-config").status_code, (401, 403))
        self.assertIn(self.client.put("/api/admin/ai-config", json={"enabled": True}).status_code, (401, 403))
        self.assertIn(self.client.post("/api/admin/ai-config/test", json={}).status_code, (401, 403))
        self.assertIn(self.client.put("/api/admin/ai-users", json={"users": []}).status_code, (401, 403))

    def test_admin_ai_config_hides_api_key_and_preserves_on_blank(self) -> None:
        self._login("masteradmin", "admin-secret-password")
        secret_key = "AIzaSy-TEST-SUPER-SECRET-KEY-999"

        put_res = self.client.put(
            "/api/admin/ai-config",
            json={
                "enabled": True,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-2.5-flash",
                "api_key": secret_key,
                "timeout_seconds": 40,
                "max_actions_per_request": 8,
            },
        )
        self.assertEqual(put_res.status_code, 200)
        body_text = put_res.get_data(as_text=True)
        self.assertNotIn(secret_key, body_text)
        self.assertNotIn("staff1-password", body_text)
        data = put_res.get_json()
        self.assertTrue(data["ai"]["enabled"])
        self.assertTrue(data["ai"]["has_api_key"])
        self.assertEqual(data["ai"]["api_key_source"], "config")
        self.assertNotIn("api_key", data["ai"])

        # Saving again with blank api_key preserves stored secret
        put_res2 = self.client.put(
            "/api/admin/ai-config",
            json={
                "enabled": True,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-2.5-flash",
                "api_key": "",
            },
        )
        self.assertEqual(put_res2.status_code, 200)
        saved_disk = json.loads(self.config_path.read_text(encoding="utf-8"))
        self.assertEqual(saved_disk["ai"]["api_key"], secret_key)

        # Env var AI_API_KEY overrides config source label without leaking key
        with patch.dict(os.environ, {"AI_API_KEY": "ENV-SECRET-VALUE-123"}):
            pub = public_ai_config(saved_disk["ai"])
            self.assertEqual(pub["api_key_source"], "env")
            self.assertTrue(pub["has_api_key"])
            self.assertNotIn("api_key", pub)

    def test_per_user_ai_permission_toggle_syncs_immediately(self) -> None:
        # Enable AI globally as Master Admin
        admin_client = self.app.test_client()
        staff_client = self.app.test_client()
        admin_client.post("/api/session/login", json={"username": "masteradmin", "password": "admin-secret-password"})
        staff_client.post("/api/session/login", json={"username": "staff1", "password": "staff1-password"})

        admin_client.put(
            "/api/admin/ai-config",
            json={
                "enabled": True,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-2.5-flash",
                "api_key": "dummy-key",
            },
        )

        # Before granting permission: admin enabled, staff1 disabled
        self.assertTrue(admin_client.get("/api/session/status").get_json()["ai_assistant_enabled"])
        self.assertFalse(staff_client.get("/api/session/status").get_json()["ai_assistant_enabled"])

        # Grant staff1 ai_assistant_use
        res = admin_client.put(
            "/api/admin/ai-users",
            json={"users": [{"username": "staff1", "ai_enabled": True}, {"username": "staff2", "ai_enabled": False}]},
        )
        self.assertEqual(res.status_code, 200)
        staff_status = staff_client.get("/api/session/status").get_json()
        self.assertTrue(staff_status["ai_assistant_enabled"])
        self.assertIn(AI_ASSISTANT_PERMISSION, staff_status["permissions"])

        # Revoke staff1 -> immediately takes effect on active session
        res2 = admin_client.put(
            "/api/admin/ai-users",
            json={"users": [{"username": "staff1", "ai_enabled": False}]},
        )
        self.assertEqual(res2.status_code, 200)
        self.assertFalse(staff_client.get("/api/session/status").get_json()["ai_assistant_enabled"])


if __name__ == "__main__":
    unittest.main()

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from qltpchay.ai_assistant import (
    AI_ASSISTANT_PERMISSION,
    _build_gemini_endpoint,
    _classify_ai_http_error,
    decrypt_ai_secret,
    encrypt_ai_secret,
    is_vertex_express_api_key,
    mask_api_key,
    normalize_ai_model_id,
)
from qltpchay.config import load_system_config, save_system_config
from qltpchay.flask_app import create_app
from qltpchay.store import InventoryStore


class AiUserCredentialsAndAuditTests(unittest.TestCase):
    """#Issue202: Kiểm thử tài khoản Gemini cá nhân (BYO), phê duyệt Admin và màn hình giám sát/audit."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.db_path = self.root / "test_ai_byo.db"
        self.config_path = self.root / "system_config.json"
        self.store = InventoryStore(self.db_path)

        # Dùng secret riêng trong môi trường test để không tạo file trong data/ thật
        self._env_patcher = patch.dict(
            os.environ,
            {"AI_CREDENTIAL_SECRET": "unit-test-secret-for-issue-202"},
            clear=False,
        )
        self._env_patcher.start()

        self.config = {
            "version": "4.6.4",
            "admin_path": "/admin",
            "server": {"host": "127.0.0.1", "port": 8000},
            "EnableLogin": True,
            "EnableMultiuserConflictCheck": False,
            "EnableAdminLockedEdit": False,
            "session_timeout_minutes": 360,
            "admin_session_timeout_minutes": 30,
            "admin": {"username": "masteradmin", "password": "admin-password"},
            "users": [
                {
                    "username": "staff_ai",
                    "password": "staff-password",
                    "permissions": [AI_ASSISTANT_PERMISSION],
                },
                {
                    "username": "staff_other",
                    "password": "staff-password",
                    "permissions": [AI_ASSISTANT_PERMISSION],
                },
            ],
            "ai": {
                "enabled": True,
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-2.5-flash",
                "api_key": "SYS_GEMINI_SECRET_KEY_123456",
                "timeout_seconds": 30,
                "max_actions_per_request": 10,
                "allow_user_own_gemini_key": True,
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
        self._env_patcher.stop()
        self.temp_dir.cleanup()

    def test_encryption_round_trip_and_tamper_detection(self) -> None:
        raw_key = "AIzaSyPersonalGeminiSecretKey998877"
        ct = encrypt_ai_secret(raw_key)
        self.assertTrue(ct.startswith("v1:"))
        self.assertNotIn(raw_key, ct)
        self.assertEqual(decrypt_ai_secret(ct), raw_key)
        self.assertEqual(mask_api_key(raw_key), "AIza...8877")

        # Giả mạo ciphertext phải thất bại xác thực MAC -> trả về rỗng
        tampered = ct[:-2] + ("AA" if ct[-2:] != "AA" else "BB")
        self.assertEqual(decrypt_ai_secret(tampered), "")

    def test_non_admin_blocked_from_credential_review_and_audit(self) -> None:
        client = self.app.test_client()
        login_res = client.post(
            "/api/session/login",
            json={"username": "staff_ai", "password": "staff-password"},
        )
        self.assertEqual(login_res.status_code, 200)

        self.assertIn(client.get("/api/admin/ai-credentials").status_code, (401, 403))
        self.assertIn(
            client.post(
                "/api/admin/ai-credentials/staff_ai/review",
                json={"decision": "approved"},
            ).status_code,
            (401, 403),
        )
        self.assertIn(client.get("/api/admin/ai-audit").status_code, (401, 403))

    def test_byo_credential_feature_disabled_blocks_registration(self) -> None:
        admin_client = self.app.test_client()
        admin_client.post(
            "/api/session/login",
            json={"username": "masteradmin", "password": "admin-password"},
        )
        upd = admin_client.put(
            "/api/admin/ai-config",
            json={
                "enabled": True,
                "provider": "gemini",
                "model": "gemini-2.5-flash",
                "allow_user_own_gemini_key": False,
            },
        )
        self.assertEqual(upd.status_code, 200)
        self.assertFalse(upd.get_json()["ai"]["allow_user_own_gemini_key"])

        staff_client = self.app.test_client()
        staff_client.post(
            "/api/session/login",
            json={"username": "staff_ai", "password": "staff-password"},
        )
        reg = staff_client.put(
            "/api/ai/my-credential",
            json={
                "account_label": "nhanvien@gmail.com",
                "api_key": "AIzaSyStaffPersonalKey1234567890",
            },
        )
        self.assertEqual(reg.status_code, 403)

    @patch("qltpchay.flask_app.request_ai_action_plan")
    def test_full_byo_approval_lifecycle_secret_safety_and_audit_dashboard(self, mock_planner) -> None:
        personal_key = "AIzaSyStaffPersonalKey1234567890"
        personal_key_v2 = "AIzaSyStaffRotatedKey0987654321"
        captured_configs = []

        def fake_planner(*, ai_config, **kwargs):
            captured_configs.append(dict(ai_config))
            return {
                "reply": "Đã kiểm tra tồn kho xong.",
                "actions": [],
            }

        mock_planner.side_effect = fake_planner

        staff_client = self.app.test_client()
        admin_client = self.app.test_client()

        staff_client.post(
            "/api/session/login",
            json={"username": "staff_ai", "password": "staff-password"},
        )
        admin_client.post(
            "/api/session/login",
            json={"username": "masteradmin", "password": "admin-password"},
        )

        # 1. User đăng ký tài khoản Gemini cá nhân -> trạng thái pending_approval, không rò rỉ raw key
        reg = staff_client.put(
            "/api/ai/my-credential",
            json={
                "account_label": "staff.ai@gmail.com",
                "model": "gemini-2.5-flash",
                "api_key": personal_key,
            },
        )
        self.assertEqual(reg.status_code, 200)
        reg_text = reg.get_data(as_text=True)
        self.assertNotIn(personal_key, reg_text)
        self.assertNotIn("encrypted_api_key", reg_text)
        reg_body = reg.get_json()
        self.assertEqual(reg_body["credential"]["status"], "pending_approval")
        self.assertEqual(reg_body["credential"]["key_hint"], "AIza...7890")

        # Kiểm tra /api/session/status báo trạng thái pending_approval
        st = staff_client.get("/api/session/status").get_json()
        self.assertTrue(st["ai_allow_user_own_key"])
        self.assertEqual(st["ai_user_credential_status"], "pending_approval")

        # 2. Chưa duyệt mà ép dùng key_mode="user_own" -> bị chặn (400)
        blocked_plan = staff_client.post(
            "/api/ai/plan",
            json={"prompt": "Xem tồn kho", "key_mode": "user_own"},
        )
        self.assertEqual(blocked_plan.status_code, 400)
        self.assertIn("chờ Master Admin phê duyệt", blocked_plan.get_json()["error"])

        # 3. Master Admin xem danh sách chờ duyệt (không rò rỉ raw key) và phê duyệt
        list_res = admin_client.get("/api/admin/ai-credentials?status=pending_approval")
        self.assertEqual(list_res.status_code, 200)
        self.assertNotIn(personal_key, list_res.get_data(as_text=True))
        self.assertEqual(len(list_res.get_json()["credentials"]), 1)

        approve_res = admin_client.post(
            "/api/admin/ai-credentials/staff_ai/review",
            json={"decision": "approved", "note": "Đã xác minh tài khoản nhân viên"},
        )
        self.assertEqual(approve_res.status_code, 200)
        self.assertEqual(approve_res.get_json()["credential"]["status"], "approved")

        # 4. Sau khi duyệt: user gọi /api/ai/plan với key_mode="user_own" -> chạy bằng key cá nhân đã giải mã
        ok_plan = staff_client.post(
            "/api/ai/plan",
            json={"prompt": "Tồn kho hôm nay thế nào?", "key_mode": "user_own"},
        )
        self.assertEqual(ok_plan.status_code, 200)
        ok_body = ok_plan.get_json()
        self.assertEqual(ok_body["key_source"], "user_own")
        self.assertNotIn(personal_key, json.dumps(ok_body))
        self.assertEqual(len(captured_configs), 1)
        self.assertEqual(captured_configs[0].get("_override_api_key"), personal_key)

        # Gọi tiếp bằng key hệ thống để kiểm tra thống kê phân tách nguồn key
        sys_plan = staff_client.post(
            "/api/ai/plan",
            json={"prompt": "Kiểm tra tồn kho bằng key hệ thống", "key_mode": "system"},
        )
        self.assertEqual(sys_plan.status_code, 200)
        self.assertEqual(sys_plan.get_json()["key_source"], "system")
        self.assertNotIn("_override_api_key", captured_configs[1])

        # 5. User đổi sang API key mới -> tự động quay về pending_approval và bị chặn lại cho đến khi duyệt lại
        rotate_res = staff_client.put(
            "/api/ai/my-credential",
            json={
                "account_label": "staff.ai@gmail.com",
                "model": "gemini-2.5-flash",
                "api_key": personal_key_v2,
            },
        )
        self.assertEqual(rotate_res.status_code, 200)
        self.assertEqual(rotate_res.get_json()["credential"]["status"], "pending_approval")
        self.assertEqual(
            staff_client.post(
                "/api/ai/plan",
                json={"prompt": "Thử lại sau khi đổi key", "key_mode": "user_own"},
            ).status_code,
            400,
        )

        # 6. Admin duyệt rồi thu hồi (revoked) -> user bị chặn dùng key cá nhân
        self.assertEqual(
            admin_client.post(
                "/api/admin/ai-credentials/staff_ai/review",
                json={"decision": "approved"},
            ).status_code,
            200,
        )
        revoke_res = admin_client.post(
            "/api/admin/ai-credentials/staff_ai/review",
            json={"decision": "revoked", "note": "Tạm thu hồi key"},
        )
        self.assertEqual(revoke_res.status_code, 200)
        self.assertEqual(revoke_res.get_json()["credential"]["status"], "revoked")
        revoked_plan = staff_client.post(
            "/api/ai/plan",
            json={"prompt": "Thử sau thu hồi", "key_mode": "user_own"},
        )
        self.assertEqual(revoked_plan.status_code, 400)
        self.assertIn("thu hồi", revoked_plan.get_json()["error"])

        # 7. Kiểm tra màn hình Giám sát & Audit (/api/admin/ai-audit)
        audit_res = admin_client.get("/api/admin/ai-audit?username=staff_ai")
        self.assertEqual(audit_res.status_code, 200)
        audit_raw = audit_res.get_data(as_text=True)
        self.assertNotIn(personal_key, audit_raw)
        self.assertNotIn(personal_key_v2, audit_raw)
        self.assertNotIn("SYS_GEMINI_SECRET_KEY_123456", audit_raw)

        audit_data = audit_res.get_json()
        summary_by_user = {row["username"]: row for row in audit_data["usage_summary"]}
        self.assertIn("staff_ai", summary_by_user)
        self.assertEqual(summary_by_user["staff_ai"]["total_plans"], 2)
        self.assertEqual(summary_by_user["staff_ai"]["user_own_key_uses"], 1)
        self.assertEqual(summary_by_user["staff_ai"]["system_key_uses"], 1)
        self.assertEqual(len(audit_data["activity_logs"]), 2)
        self.assertTrue(len(audit_data["audit_events"]) >= 4)

        # Kiểm tra lọc theo event_type
        filtered = admin_client.get(
            "/api/admin/ai-audit?event_type=user_credential_revoked"
        ).get_json()
        self.assertEqual(len(filtered["audit_events"]), 1)
        self.assertEqual(filtered["audit_events"][0]["target_username"], "staff_ai")

        # 8. User tự gỡ bỏ credential cá nhân
        del_res = staff_client.delete("/api/ai/my-credential")
        self.assertEqual(del_res.status_code, 200)
        self.assertTrue(del_res.get_json()["deleted"])
        self.assertIsNone(staff_client.get("/api/ai/my-credential").get_json()["credential"])

    def test_issue203_model_normalization_vertex_express_routing_and_error_classification(self) -> None:
        self.assertEqual(normalize_ai_model_id("Gemini 3.5 Flash Lite"), "gemini-3.5-flash-lite")
        self.assertEqual(normalize_ai_model_id("models/Gemini-2.5-Flash"), "gemini-2.5-flash")
        self.assertEqual(normalize_ai_model_id("gemini-2.5-flash-lite"), "gemini-2.5-flash-lite")

        self.assertTrue(is_vertex_express_api_key("AQ.Ab8RN6MockVertexKey123456"))
        self.assertFalse(is_vertex_express_api_key("AIzaSyMockAIStudioKey123456"))

        # AQ. key defaults to AI Studio (generativelanguage) because AI Studio also issues AQ. keys
        url_aq_default, is_v_default = _build_gemini_endpoint(
            "https://generativelanguage.googleapis.com/v1beta",
            "Gemini 3.5 Flash Lite",
            "AQ.Ab8RN6MockKey123456",
            action="generateContent",
        )
        self.assertFalse(is_v_default)
        self.assertEqual(
            url_aq_default,
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
        )

        # Fallback (force_vertex=True) routes to Vertex AI Express Mode
        url_vertex, is_v = _build_gemini_endpoint(
            "https://generativelanguage.googleapis.com/v1beta",
            "Gemini 3.5 Flash Lite",
            "AQ.Ab8RN6MockVertexKey123456",
            action="generateContent",
            force_vertex=True,
        )
        self.assertTrue(is_v)
        self.assertEqual(
            url_vertex,
            "https://aiplatform.googleapis.com/v1/publishers/google/models/gemini-3.5-flash-lite:generateContent",
        )

        url_vertex_test, is_v_test = _build_gemini_endpoint(
            "https://generativelanguage.googleapis.com/v1beta",
            "Gemini 3.5 Flash Lite",
            "AQ.Ab8RN6MockVertexKey123456",
            action="get_model",
            force_vertex=True,
        )
        self.assertTrue(is_v_test)
        self.assertEqual(
            url_vertex_test,
            "https://aiplatform.googleapis.com/v1/publishers/google/models/gemini-3.5-flash-lite:countTokens",
        )

        url_studio, is_v_studio = _build_gemini_endpoint(
            "https://generativelanguage.googleapis.com/v1beta",
            "Gemini 2.5 Flash",
            "AIzaSyMockAIStudioKey123456",
            action="generateContent",
        )
        self.assertFalse(is_v_studio)
        self.assertEqual(
            url_studio,
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        )

        msg_invalid_key, tag1 = _classify_ai_http_error(
            400,
            json.dumps({"error": {"code": 400, "message": "API key not valid.", "details": [{"reason": "API_KEY_INVALID"}]}}),
            model="gemini-2.5-flash",
            provider="gemini",
        )
        self.assertEqual(tag1, "API_KEY_INVALID")
        self.assertIn("API Key AI không hợp lệ", msg_invalid_key)

        msg_not_found, tag2 = _classify_ai_http_error(
            404,
            json.dumps({"error": {"code": 404, "status": "NOT_FOUND", "message": "Publisher model not found"}}),
            model="gemini-9.9-fake",
            provider="gemini",
        )
        self.assertEqual(tag2, "NOT_FOUND")
        self.assertIn("gemini-9.9-fake", msg_not_found)

    @patch("qltpchay.ai_assistant.urllib.request.urlopen")
    def test_issue204_list_available_models_and_model_only_update(self, mock_urlopen) -> None:
        class _FakeResp:
            status = 200

            def __init__(self, body: dict) -> None:
                self._raw = json.dumps(body).encode("utf-8")

            def read(self, _n: int = -1) -> bytes:
                return self._raw

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        mock_urlopen.return_value = _FakeResp(
            {
                "models": [
                    {
                        "name": "models/embedding-001",
                        "displayName": "Embedding",
                        "supportedGenerationMethods": ["embedContent"],
                    },
                    {
                        "name": "models/gemini-3.5-flash",
                        "displayName": "Gemini 3.5 Flash",
                        "supportedGenerationMethods": ["generateContent"],
                    },
                    {
                        "name": "models/gemini-2.5-pro",
                        "displayName": "Gemini 2.5 Pro",
                        "supportedGenerationMethods": ["generateContent"],
                    },
                ]
            }
        )

        admin_client = self.app.test_client()
        staff_client = self.app.test_client()
        admin_client.post("/api/session/login", json={"username": "masteradmin", "password": "admin-password"})
        staff_client.post("/api/session/login", json={"username": "staff_ai", "password": "staff-password"})

        # Non-admin bị chặn ở endpoint admin models
        self.assertIn(staff_client.post("/api/admin/ai-config/models", json={}).status_code, (401, 403))

        # Admin tải danh sách model bằng key hệ thống đã lưu -> lọc đúng generateContent, không lộ key
        adm_res = admin_client.post("/api/admin/ai-config/models", json={})
        self.assertEqual(adm_res.status_code, 200)
        self.assertNotIn("SYS_GEMINI_SECRET_KEY_123456", adm_res.get_data(as_text=True))
        adm_models = [m["id"] for m in adm_res.get_json()["models"]]
        self.assertEqual(adm_models, ["gemini-3.5-flash", "gemini-2.5-pro"])

        # User đăng ký key cá nhân -> Admin duyệt -> User tải danh sách model không cần nhập lại key
        personal_key = "AQ.AbMockPersonalKey987654321"
        self.assertEqual(
            staff_client.put(
                "/api/ai/my-credential",
                json={"account_label": "staff@gmail.com", "model": "gemini-2.5-pro", "api_key": personal_key},
            ).status_code,
            200,
        )
        self.assertEqual(
            admin_client.post(
                "/api/admin/ai-credentials/staff_ai/review",
                json={"decision": "approved"},
            ).status_code,
            200,
        )
        user_models_res = staff_client.post("/api/ai/my-credential/models", json={})
        self.assertEqual(user_models_res.status_code, 200)
        self.assertNotIn(personal_key, user_models_res.get_data(as_text=True))
        self.assertEqual([m["id"] for m in user_models_res.get_json()["models"]], ["gemini-3.5-flash", "gemini-2.5-pro"])

        # User đổi model sang gemini-3.5-flash mà để trống api_key -> giữ nguyên trạng thái approved!
        upd_model = staff_client.put(
            "/api/ai/my-credential",
            json={"account_label": "staff@gmail.com", "model": "gemini-3.5-flash", "api_key": ""},
        )
        self.assertEqual(upd_model.status_code, 200)
        cred = upd_model.get_json()["credential"]
        self.assertEqual(cred["model"], "gemini-3.5-flash")
        self.assertEqual(cred["status"], "approved")


if __name__ == "__main__":
    unittest.main()

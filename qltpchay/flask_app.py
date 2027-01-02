"""Flask application factory for the staged HTTP migration."""

from __future__ import annotations

import hashlib
import base64
import csv
import io
import json
import mimetypes
import os
import secrets
import uuid
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Flask, Response, current_app, jsonify, redirect, request, send_file
from werkzeug.exceptions import HTTPException

from .ai_assistant import (
    AI_ASSISTANT_PERMISSION,
    AI_PLAN_TTL_SECONDS,
    build_store_context_for_ai,
    check_ai_rate_limit,
    create_ai_plan_id,
    decrypt_ai_secret,
    encrypt_ai_secret,
    execute_ai_action_plan,
    list_available_ai_models,
    mask_api_key,
    normalize_ai_model_id,
    public_ai_config,
    request_ai_action_plan,
    resolve_ai_runtime_for_user,
    test_ai_connection,
    user_can_use_ai_assistant,
    validate_ai_base_url,
    validate_ai_images,
    validate_and_enrich_ai_plan,
)
from .auth import (
    AdminSessionManager,
    build_port_scoped_cookie_name,
    build_session_cookie_name_candidates,
)
from .config import (
    _normalize_ai_config,
    _normalize_mail_config,
    _normalize_public_web_config,
    load_system_config,
    save_system_config,
)
from .constants import ADMIN_SESSION_COOKIE, APP_ENV, APP_NAME, CONFIG_PATH, DATA_DIR, STATIC_DIR
from .helpers import get_product_min_unit, resize_image_bytes
from .js_asset_versions import JavaScriptAssetVersionManager
from .logger import log_error, log_info
from .lunar_calendar import (
    PREORDER_REMINDER_WINDOW_DAYS,
    next_preorder_lunar_date,
    solar_to_vietnamese_lunar,
)
from .mailer import send_mail_notification
from .store import (
    BulkOrderRequestDuplicateError,
    InventoryStore,
    ProcurementBatchStartConflictError,
    SyncConflictError,
)


LONG_LIVED_CACHE = "public, max-age=31536000, immutable"
SHORT_LIVED_CACHE = "public, max-age=3600"
REVALIDATED_CACHE = "no-cache, must-revalidate"


def _public_mail_config(mail_config: dict | None) -> dict:
    config = mail_config if isinstance(mail_config, dict) else {}
    return {
        "enabled": bool(config.get("enabled")),
        "smtp_host": str(config.get("smtp_host") or ""),
        "smtp_port": int(config.get("smtp_port") or 587),
        "username": str(config.get("username") or ""),
        "has_password": bool(config.get("password")),
        "from_email": str(config.get("from_email") or ""),
        "to_emails": [
            str(email or "").strip()
            for email in (config.get("to_emails") or [])
            if str(email or "").strip()
        ],
        "use_tls": bool(config.get("use_tls")),
        "use_ssl": bool(config.get("use_ssl")),
        "subject_prefix": str(config.get("subject_prefix") or ""),
    }


def _master_csv_columns(entity_type: str) -> list[str]:
    if entity_type == "products":
        return [
            "id", "global_id", "name", "category", "unit", "price", "sale_price",
            "low_stock_threshold", "shelf_life_days", "storage_life_days", "images",
            "details", "recipe", "note", "is_public", "is_deleted", "deleted_at",
            "created_at", "updated_at",
        ]
    if entity_type == "customers":
        return ["id", "name", "phone", "address", "zaloUrl", "createdAt", "updatedAt", "deletedAt"]
    if entity_type == "suppliers":
        return ["id", "name", "phone", "address", "note", "createdAt", "updatedAt", "deletedAt"]
    raise ValueError("Loại dữ liệu master không hợp lệ.")


def _build_master_csv_bytes(entity_type: str, records: list[dict]) -> bytes:
    output = io.StringIO()
    columns = _master_csv_columns(entity_type)
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        row = {}
        for key in columns:
            value = record.get(key)
            if value is None:
                row[key] = ""
            elif key == "images" and isinstance(value, list):
                row[key] = json.dumps(value, ensure_ascii=False)
            else:
                row[key] = str(value)
        writer.writerow(row)
    return output.getvalue().encode("utf-8-sig")


def _parse_csv_float(value: str, field_name: str, default: float | None = None) -> float | None:
    cleaned = str(value or "").strip()
    if not cleaned:
        return default
    try:
        return float(cleaned)
    except ValueError as error:
        raise ValueError(f"Giá trị số không hợp lệ ở cột '{field_name}': {cleaned}") from error


def _parse_master_csv_records(entity_type: str, raw_csv: str) -> list[dict]:
    raw_text = str(raw_csv or "").lstrip("\ufeff").strip()
    if not raw_text:
        raise ValueError("File CSV import đang trống.")
    try:
        reader = csv.DictReader(io.StringIO(raw_text))
    except csv.Error as error:
        raise ValueError("Không đọc được định dạng CSV.") from error
    if not reader.fieldnames:
        raise ValueError("File CSV thiếu dòng tiêu đề (header).")
    normalized_headers = {str(field or "").strip() for field in reader.fieldnames if field}
    required_headers = set(_master_csv_columns(entity_type))
    if entity_type == "products":
        required_headers = {
            "name", "category", "unit", "price", "sale_price", "low_stock_threshold",
        }
    elif entity_type in {"customers", "suppliers"}:
        required_headers = {"name", "phone"}
    missing_headers = sorted(required_headers - normalized_headers)
    if missing_headers:
        raise ValueError(
            "File CSV không đúng mẫu cho dữ liệu "
            f"{entity_type}. Thiếu cột: {', '.join(missing_headers)}."
        )

    records: list[dict] = []
    for row in reader:
        data = {
            str(key or "").strip(): str(value or "").strip()
            for key, value in row.items()
            if key
        }
        if not any(data.values()):
            continue
        if entity_type == "products":
            price = _parse_csv_float(data.get("price", ""), "price", 0)
            threshold = _parse_csv_float(data.get("low_stock_threshold", ""), "low_stock_threshold", 5)
            shelf_life_days = _parse_csv_float(data.get("shelf_life_days", ""), "shelf_life_days", None)
            storage_life_days = _parse_csv_float(data.get("storage_life_days", ""), "storage_life_days", None)
            records.append({
                "id": data.get("id", ""),
                "global_id": data.get("global_id", ""),
                "name": data.get("name", ""),
                "category": data.get("category", ""),
                "unit": data.get("unit", ""),
                "price": 0 if price is None else price,
                "sale_price": _parse_csv_float(data.get("sale_price", ""), "sale_price", None),
                "low_stock_threshold": 5 if threshold is None else threshold,
                "shelf_life_days": shelf_life_days,
                "storage_life_days": storage_life_days,
                "images": data.get("images", ""),
                "details": data.get("details", ""),
                "recipe": data.get("recipe", ""),
                "note": data.get("note", ""),
                "is_deleted": data.get("is_deleted", ""),
                "deleted_at": data.get("deleted_at", ""),
                "created_at": data.get("created_at", ""),
                "updated_at": data.get("updated_at", ""),
            })
            continue
        base_record = {
            "id": data.get("id", ""),
            "name": data.get("name", ""),
            "phone": data.get("phone", ""),
            "address": data.get("address", ""),
            "createdAt": data.get("createdAt", ""),
            "updatedAt": data.get("updatedAt", ""),
            "deletedAt": data.get("deletedAt", "") or None,
        }
        if entity_type == "customers":
            base_record["zaloUrl"] = data.get("zaloUrl", "")
        else:
            base_record["note"] = data.get("note", "")
        records.append(base_record)
    return records


def _validate_import_entity_match(import_entity_type: str, payload: dict) -> None:
    source_entity_type = str(payload.get("entity_type") or "").strip().lower()
    if source_entity_type and source_entity_type != import_entity_type:
        raise ValueError(
            "File import không đúng loại dữ liệu. "
            f"Bạn đang import '{source_entity_type}' vào '{import_entity_type}'."
        )


def create_app(
    *,
    database_path: str | Path,
    system_config: dict | None = None,
    testing: bool = False,
    store: InventoryStore | None = None,
    admin_sessions: AdminSessionManager | None = None,
) -> Flask:
    """Build an isolated Flask app; callers must choose the database explicitly."""
    if database_path is None or not str(database_path).strip():
        raise ValueError("database_path is required; Flask must not select a runtime DB implicitly.")
    if system_config is None:
        if testing:
            raise ValueError("Testing apps must receive an explicit system_config.")
        # Runtime selection follows APP_ENV via CONFIG_PATH; no config is read at import time.
        system_config = load_system_config(CONFIG_PATH)
    if not isinstance(system_config, dict):
        raise ValueError("system_config must be supplied explicitly.")

    resolved_db_path = Path(database_path).expanduser().resolve()
    if testing and resolved_db_path.is_relative_to(DATA_DIR.resolve()):
        raise ValueError("Testing apps must not use a database under the runtime data directory.")

    config = deepcopy(system_config)
    admin_path = str(config.get("admin_path") or "/admin").strip()
    admin_path = "/" + admin_path.strip("/")
    if admin_path == "/":
        raise ValueError("admin_path must not overlap the public root route.")
    config["admin_path"] = admin_path

    asset_manifest = Path(
        config.get("asset_versions_path") or (DATA_DIR / "js_asset_versions.json")
    ).expanduser().resolve()
    if testing and asset_manifest.is_relative_to(DATA_DIR.resolve()):
        raise ValueError("Testing apps must use a temporary JavaScript asset manifest.")

    configured_runtime_config = config.get("config_path")
    if testing and configured_runtime_config:
        resolved_config_path = Path(configured_runtime_config).expanduser().resolve()
        if resolved_config_path.is_relative_to(DATA_DIR.resolve()):
            raise ValueError("Testing apps cannot read or write runtime system config files.")

    image_root = Path(config.get("image_root") or (DATA_DIR / "images")).expanduser().resolve()
    if testing and image_root.is_relative_to(DATA_DIR.resolve()):
        raise ValueError("Testing apps must use a temporary image directory.")

    app = Flask(__name__, static_folder=None)
    app.config.update(
        TESTING=bool(testing),
        DATABASE_PATH=str(resolved_db_path),
        SYSTEM_CONFIG=config,
        STATIC_ROOT=str(STATIC_DIR.resolve()),
        IMAGE_ROOT=str(image_root),
        ASSET_VERSIONS_PATH=str(asset_manifest),
    )

    resolved_store = store if store is not None else InventoryStore(resolved_db_path)
    resolved_store.enable_multiuser_conflict_check = bool(
        config.get("EnableMultiuserConflictCheck", True)
    )
    resolved_sessions = admin_sessions
    if resolved_sessions is None:
        resolved_sessions = AdminSessionManager(
            str(config.get("admin", {}).get("username") or ""),
            str(config.get("admin", {}).get("password") or ""),
            users=config.get("users", []),
            user_timeout_minutes=config.get("session_timeout_minutes", 360),
            admin_timeout_minutes=config.get("admin_session_timeout_minutes", 30),
        )
    asset_versions = JavaScriptAssetVersionManager(
        static_root=Path(app.config["STATIC_ROOT"]),
        manifest_path=asset_manifest,
        app_version=str(config.get("version") or "3.38.0"),
    )
    asset_versions.refresh_all()

    app.extensions["qltpchay.store"] = resolved_store
    app.extensions["qltpchay.admin_sessions"] = resolved_sessions
    app.extensions["qltpchay.asset_versions"] = asset_versions

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        if isinstance(error, HTTPException):
            return error
        log_error(
            f"Flask request failed: {request.method} {request.path}",
            exc_info=True,
        )
        return jsonify({"error": "Lỗi hệ thống nội bộ."}), 500

    def get_session_token() -> str | None:
        cookie_names = build_session_cookie_name_candidates(
            ADMIN_SESSION_COOKIE,
            request.host,
        )
        for cookie_name in cookie_names:
            token = request.cookies.get(cookie_name)
            if token:
                return token
        return None

    def require_authenticated_session() -> Response | tuple[Response, int] | None:
        # #Issue182: Match the legacy API login gate and preserve passive sync session behavior.
        if not current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            return None
        should_touch = (
            str(request.headers.get("X-Session-Activity") or "").strip().lower()
            != "passive"
        )
        session, expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=should_touch,
        )
        if session:
            return None
        if expired:
            payload = {"error": "Phiên đăng nhập đã hết hạn.", "session_expired": True}
        else:
            payload = {"error": "Cần đăng nhập hệ thống."}
        return jsonify(payload), 401

    def require_admin_session() -> Response | tuple[Response, int] | None:
        # Issue #182: base-unit conversion is always restricted to Master Admin, matching legacy.
        should_touch = (
            str(request.headers.get("X-Session-Activity") or "").strip().lower()
            != "passive"
        )
        session, expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=should_touch,
        )
        if session and str(session.get("role") or "") == "admin":
            return None
        if expired:
            payload = {"error": "Phiên đăng nhập đã hết hạn.", "session_expired": True}
        else:
            payload = {"error": "Cần đăng nhập Master Admin."}
        return jsonify(payload), 401

    def require_inventory_adjust_session() -> Response | tuple[Response, int] | None:
        should_touch = (
            str(request.headers.get("X-Session-Activity") or "").strip().lower()
            != "passive"
        )
        session, expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=should_touch,
        )
        if expired:
            return jsonify({"error": "Phiên đăng nhập đã hết hạn.", "session_expired": True}), 401
        if not session:
            return jsonify({
                "error": "Cần đăng nhập tài khoản có quyền điều chỉnh tồn."
            }), 401
        permissions = {
            str(permission or "").strip()
            for permission in (session.get("permissions") or [])
            if str(permission or "").strip()
        }
        if str(session.get("role") or "") == "admin" or "inventory_adjust_manage" in permissions:
            return None
        return jsonify({"error": "Tài khoản này không có quyền điều chỉnh tồn trực tiếp."}), 401

    def require_named_permission(
        permission_name: str,
        error_message: str,
    ) -> Response | tuple[Response, int] | None:
        if not current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            return None
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }
        if str((session or {}).get("role") or "") == "admin" or permission_name in permissions:
            return None
        return jsonify({"error": error_message}), 401

    def require_document_cancel_approval() -> Response | tuple[Response, int] | None:
        if not current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            return jsonify({
                "error": "Cần bật EnableLogin để dùng luồng hủy có phê duyệt."
            }), 400
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }
        if (
            str((session or {}).get("role") or "") == "admin"
            or "document_cancel_approve" in permissions
        ):
            return None
        return jsonify({"error": "Tài khoản này không có quyền duyệt yêu cầu hủy chứng từ."}), 401

    def current_actor_name() -> str:
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        return str((session or {}).get("username") or "Nhân viên")

    def procurement_public_config() -> dict:
        procurement = current_app.config["SYSTEM_CONFIG"].get("procurement", {})
        return {
            "batch_planner_enabled": bool(procurement.get("batch_planner_enabled", True)),
            "allow_daily_quick_shortage_flow": bool(
                procurement.get("allow_daily_quick_shortage_flow", True)
            ),
            "required_login_for_batch_mode": bool(
                procurement.get("required_login_for_batch_mode", True)
            ),
        }

    def procurement_lock_timeout() -> int:
        procurement = current_app.config["SYSTEM_CONFIG"].get("procurement", {})
        try:
            return max(1, int(procurement.get("batch_lock_timeout_minutes", 180)))
        except (TypeError, ValueError):
            return 180

    def procurement_permission_payload(
        status: dict | None = None,
        *,
        include_lock_owner: bool = True,
    ) -> dict:
        config = current_app.config["SYSTEM_CONFIG"].get("procurement", {})
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        username = str((session or {}).get("username") or "")
        role = str((session or {}).get("role") or "")
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }
        manager_usernames = config.get("planner_manager_usernames", [])
        can_manage = (
            role == "admin"
            or "procurement_batch_manage" in permissions
            or (
                isinstance(manager_usernames, list)
                and username in {str(entry or "").strip() for entry in manager_usernames}
            )
        )
        current_status = status
        if include_lock_owner and current_status is None:
            current_status = store.get_procurement_status(
                lock_timeout_minutes=procurement_lock_timeout(),
            )
        return {
            "can_manage_batch": can_manage,
            "is_lock_owner": bool(username)
            and include_lock_owner
            and str(((current_status or {}).get("lock") or {}).get("owner_username") or "") == username,
        }

    def procurement_status_payload() -> dict:
        store = current_app.extensions["qltpchay.store"]
        status = store.get_procurement_status(
            lock_timeout_minutes=procurement_lock_timeout(),
        )
        return {
            **status,
            "config": procurement_public_config(),
            "permissions": procurement_permission_payload(status),
        }

    def require_procurement_manager() -> Response | tuple[Response, int] | None:
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        procurement = config.get("procurement", {})
        if (
            procurement.get("required_login_for_batch_mode", True)
            and not config.get("EnableLogin")
        ):
            return jsonify(
                {"error": "Batch mode cần bật EnableLogin để xác định người giữ khóa."}
            ), 400
        if not procurement_permission_payload(include_lock_owner=False)["can_manage_batch"]:
            return jsonify({"error": "Tài khoản này không có quyền xử lý kỳ gom nhập."}), 401
        return None

    def procurement_json_payload() -> tuple[dict | None, tuple[Response, int] | None]:
        if not request.get_data(cache=True):
            return None, (jsonify({"error": "Thiếu dữ liệu gửi lên."}), 400)
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return None, (jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400)
        return payload, None

    def session_status_payload(session_token: str | None = None) -> dict:
        token = session_token if session_token is not None else get_session_token()
        session = current_app.extensions["qltpchay.admin_sessions"].get_session(
            token,
            touch=False,
        )
        config = current_app.config["SYSTEM_CONFIG"]
        role = str((session or {}).get("role") or "")

        def timeout_minutes(key: str, fallback: int) -> int:
            try:
                return max(1, int(config.get(key, fallback)))
            except (TypeError, ValueError):
                return fallback

        user_timeout = timeout_minutes("session_timeout_minutes", 360)
        admin_timeout = timeout_minutes("admin_session_timeout_minutes", 30)
        admin_path = str(config.get("admin_path", "/admin")).lower()
        if not admin_path.startswith("/"):
            admin_path = "/" + admin_path
        pagination = config.get("pagination", {})

        def page_size(key: str) -> int:
            try:
                return max(1, int(pagination.get(key, 10)))
            except (TypeError, ValueError):
                return 10

        session_permissions = [
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        ]
        ai_cfg = config.get("ai") or {}
        ai_enabled_for_session = bool(session) and user_can_use_ai_assistant(
            ai_config=ai_cfg,
            role=role,
            permissions=session_permissions,
        )
        ai_allow_own = bool(ai_cfg.get("allow_user_own_gemini_key", False))
        session_username = str((session or {}).get("username") or "").strip()
        user_cred_status = "none"
        if session and session_username and ai_allow_own:
            store_inst = current_app.extensions.get("qltpchay.store")
            if store_inst is not None:
                cred = store_inst.get_ai_user_credential(session_username, include_secret=False)
                if cred:
                    user_cred_status = str(cred.get("status") or "none")

        return {
            "authenticated": bool(session),
            "username": session_username,
            "role": role,
            "admin_path": admin_path,
            "permissions": session_permissions,
            "is_admin": role == "admin",
            "ai_assistant_enabled": ai_enabled_for_session,
            "ai_allow_user_own_key": ai_allow_own,
            "ai_user_credential_status": user_cred_status,
            "enable_login": bool(config.get("EnableLogin")),
            "enable_admin_locked_edit": bool(config.get("EnableAdminLockedEdit", False)),
            "session_started_at": str((session or {}).get("started_at") or ""),
            "timeout_minutes": admin_timeout if role == "admin" else user_timeout,
            "app": {"name": APP_NAME, "version": str(config.get("version") or "3.38.0")},
            "debug": {"sync_state": bool(config.get("debug", {}).get("sync_state"))},
            "pagination": {
                "items_per_page": page_size("items_per_page"),
                "documents_per_page": page_size("documents_per_page"),
            },
        }

    def add_login_cookies(response: Response, token: str, role: str) -> None:
        config = current_app.config["SYSTEM_CONFIG"]
        timeout = config.get("admin_session_timeout_minutes", 30) if role == "admin" else config.get("session_timeout_minutes", 360)
        try:
            max_age = max(1, int(timeout)) * 60
        except (TypeError, ValueError):
            max_age = (30 if role == "admin" else 360) * 60
        cookie_name = build_port_scoped_cookie_name(ADMIN_SESSION_COOKIE, request.host)
        response.headers.add(
            "Set-Cookie",
            f"{cookie_name}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}",
        )
        if cookie_name != ADMIN_SESSION_COOKIE:
            response.headers.add(
                "Set-Cookie",
                f"{ADMIN_SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0",
            )

    def clear_session_cookies(response: Response) -> None:
        for cookie_name in build_session_cookie_name_candidates(
            ADMIN_SESSION_COOKIE,
            request.host,
        ):
            response.headers.add(
                "Set-Cookie",
                f"{cookie_name}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0",
            )

    def perform_login(*, require_admin: bool, message: str):
        payload = request.get_json(silent=True) or {}
        password = str(payload.get("password", "")).strip()
        sessions = current_app.extensions["qltpchay.admin_sessions"]
        try:
            account_type = str(payload.get("account_type", "") or payload.get("accountType", "")).strip()
            if require_admin:
                session = sessions.login(
                    str(payload.get("username", "")).strip(),
                    password,
                    require_admin=True,
                )
            elif account_type:
                session = sessions.login_by_account_type(account_type, password)
            else:
                session = sessions.login(str(payload.get("username", "")).strip(), password)
        except ValueError as error:
            return jsonify({"error": str(error)}), 401

        response = jsonify({
            "message": message,
            **session_status_payload(session_token=session["token"]),
        })
        add_login_cookies(response, session["token"], str(session.get("role") or ""))
        return response

    @app.get("/api/session/status")
    @app.get(f"{admin_path}/api/session/status")
    @app.get("/api/admin/status")
    @app.get(f"{admin_path}/api/admin/status")
    def get_auth_status():
        return jsonify(session_status_payload())

    @app.post("/api/session/login")
    @app.post(f"{admin_path}/api/session/login")
    def login_session():
        return perform_login(require_admin=False, message="Đã đăng nhập hệ thống.")

    @app.post("/api/admin/login")
    @app.post(f"{admin_path}/api/admin/login")
    def login_admin():
        return perform_login(require_admin=True, message="Đã đăng nhập Master Admin.")

    @app.post("/api/session/logout")
    @app.post(f"{admin_path}/api/session/logout")
    @app.post("/api/admin/logout")
    @app.post(f"{admin_path}/api/admin/logout")
    def logout_session():
        current_app.extensions["qltpchay.admin_sessions"].logout(get_session_token())
        message = (
            "Đã đăng xuất Master Admin."
            if request.path.lower().endswith("/api/admin/logout")
            else "Đã đăng xuất hệ thống."
        )
        response = jsonify({
            "message": message,
            **session_status_payload(session_token=""),
        })
        clear_session_cookies(response)
        return response

    def serve_static(
        relative_path: str,
        *,
        is_asset: bool = True,
    ) -> Response | tuple[Response, int]:
        root = Path(app.config["STATIC_ROOT"] if is_asset else app.config["IMAGE_ROOT"]).resolve()
        target = (root / relative_path).resolve()
        if (target != root and root not in target.parents) or not target.is_file():
            return jsonify({"error": "Không tìm thấy file."}), 404

        payload = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        cache_control = SHORT_LIVED_CACHE
        if is_asset and target.suffix.lower() == ".html":
            payload = asset_versions.inject_index_versions(payload.decode("utf-8")).encode("utf-8")
            content_type = "text/html; charset=utf-8"
            cache_control = REVALIDATED_CACHE
        elif is_asset and target.suffix.lower() == ".js":
            relative_js_path = target.relative_to(root).as_posix()
            payload = asset_versions.rewrite_module_imports(
                relative_js_path, payload.decode("utf-8")
            ).encode("utf-8")
            content_type = "application/javascript; charset=utf-8"
            cache_control = (
                LONG_LIVED_CACHE
                if request.args.get("v")
                else REVALIDATED_CACHE
            )
        elif request.args.get("v"):
            cache_control = LONG_LIVED_CACHE

        etag = hashlib.sha256(payload).hexdigest()
        if request.if_none_match.contains(etag):
            response = Response(status=304)
        else:
            response = Response(payload, status=200, mimetype=content_type)
        response.set_etag(etag)
        response.headers["Cache-Control"] = cache_control
        return response

    @app.get("/")
    def public_home() -> Response:
        return serve_static("public_products.html")

    @app.get(admin_path)
    @app.get(admin_path + "/")
    def admin_home() -> Response:
        return serve_static("index.html")

    @app.get("/ProductList")
    def product_list() -> Response:
        return serve_static("public_products.html")

    @app.get("/favicon.ico")
    def favicon() -> Response:
        return Response(status=204)

    @app.get("/static/<path:relative_path>")
    @app.get(f"{admin_path}/static/<path:relative_path>")
    def static_asset(relative_path: str) -> Response:
        return serve_static(relative_path)

    @app.get("/images/<path:relative_path>")
    @app.get(f"{admin_path}/images/<path:relative_path>")
    def uploaded_image(relative_path: str) -> Response:
        return serve_static(relative_path, is_asset=False)

    # Issue #182: Preserve the public Zalo OAuth redirect, PKCE cookie, and callback response.
    @app.get("/api/public/zalo-login")
    @app.get(f"{admin_path}/api/public/zalo-login")
    def start_zalo_login():
        config = current_app.config["SYSTEM_CONFIG"]
        zalo_config = config.get("zalo_login", {})
        app_id = zalo_config.get("app_id")
        if zalo_config.get("mock_test_mode"):
            return redirect("./zalo-callback?code=MOCK_CODE", code=302)
        if not app_id:
            return jsonify({"error": "Chưa cấu hình Zalo App ID."}), 400

        redirect_uri = zalo_config.get("callback_url")
        if not redirect_uri:
            forwarded_proto = request.headers.get("X-Forwarded-Proto")
            forwarded_host = request.headers.get("X-Forwarded-Host")
            host = forwarded_host or request.headers.get("Host") or "localhost"
            if forwarded_proto:
                protocol = forwarded_proto
            else:
                protocol = "https" if "localhost" not in host and "127.0.0.1" not in host else "http"
            raw_path = request.path
            raw_prefix = raw_path.split("/api/", 1)[0] if "/api/" in raw_path else ""
            forwarded_prefix = request.headers.get("X-Forwarded-Prefix") or ""
            if not forwarded_prefix and not raw_prefix:
                referer = request.headers.get("Referer")
                if referer:
                    from urllib.parse import urlparse
                    reference_path = urlparse(referer).path
                    if reference_path.endswith("/index.html"):
                        reference_path = reference_path[:-11]
                    if reference_path.endswith("/"):
                        reference_path = reference_path[:-1]
                    if "/api/" in reference_path:
                        reference_path = reference_path.split("/api/", 1)[0]
                    forwarded_prefix = reference_path
            prefix = (raw_prefix or forwarded_prefix or "").rstrip("/")
            callback_path = f"{prefix}/api/public/zalo-callback"
            redirect_uri = f"{protocol}://{host}{callback_path}"

        import urllib.parse
        code_verifier = base64.urlsafe_b64encode(os.urandom(32)).decode("utf-8").rstrip("=")
        code_challenge = base64.urlsafe_b64encode(
            hashlib.sha256(code_verifier.encode("utf-8")).digest()
        ).decode("utf-8").rstrip("=")
        auth_url = (
            "https://oauth.zaloapp.com/v4/permission"
            f"?app_id={app_id}&redirect_uri={urllib.parse.quote(redirect_uri, safe='')}"
            f"&code_challenge={code_challenge}&state=zalo_login"
        )
        response = redirect(auth_url, code=302)
        response.set_cookie(
            "zalo_code_verifier",
            code_verifier,
            max_age=300,
            path="/",
            httponly=True,
            samesite="Lax",
        )
        return response

    @app.get("/api/public/zalo-callback")
    @app.get(f"{admin_path}/api/public/zalo-callback")
    def finish_zalo_login():
        code = str(request.args.get("code") or "").strip()
        if not code:
            return jsonify({"error": "Missing code"}), 400
        config = current_app.config["SYSTEM_CONFIG"]
        zalo_config = config.get("zalo_login", {})
        zalo_id = ""
        name = ""
        avatar = ""
        phone = ""
        if zalo_config.get("mock_test_mode") and code == "MOCK_CODE":
            zalo_id = "mock_zalo_123456"
            name = "Khách Zalo Test"
            phone = "0999999999"
        else:
            import urllib.error
            import urllib.parse
            import urllib.request

            verifier = request.cookies.get("zalo_code_verifier", "")
            app_id = zalo_config.get("app_id")
            secret_key = zalo_config.get("secret_key")
            if not app_id or not secret_key:
                return jsonify({"error": "Zalo config missing"}), 500
            try:
                token_data_bytes = urllib.parse.urlencode({
                    "app_id": app_id,
                    "grant_type": "authorization_code",
                    "code": code,
                    "code_verifier": verifier,
                }).encode("utf-8")
                token_request = urllib.request.Request(
                    "https://oauth.zaloapp.com/v4/access_token",
                    data=token_data_bytes,
                    headers={
                        "secret_key": secret_key,
                        "Content-Type": "application/x-www-form-urlencoded",
                    },
                )
                with urllib.request.urlopen(token_request) as token_response:
                    token_data = json.loads(token_response.read())
                access_token = token_data.get("access_token")
                if not access_token:
                    return jsonify({"error": "Could not get access token"}), 400
                user_request = urllib.request.Request(
                    "https://graph.zalo.me/v2.0/me?fields=id,name,picture",
                    headers={"access_token": access_token},
                )
                with urllib.request.urlopen(user_request) as user_response:
                    user_data = json.loads(user_response.read())
                if user_data.get("error", 0) != 0:
                    return jsonify({"error": user_data}), 400
                zalo_id = str(user_data.get("id", ""))
                name = user_data.get("name", "")
                picture = user_data.get("picture", {})
                if isinstance(picture, dict) and "data" in picture:
                    avatar = picture["data"].get("url", "")
            except urllib.error.HTTPError as error:
                error_body = error.read().decode("utf-8", errors="ignore")
                return jsonify({"error": f"HTTP {error.code}", "details": error_body}), 500
            except Exception as error:
                return jsonify({"error": str(error)}), 500
        if not zalo_id:
            return jsonify({"error": "Could not get Zalo ID"}), 400
        store = current_app.extensions["qltpchay.store"]
        customer = store.upsert_zalo_customer(
            zalo_id=zalo_id,
            name=name,
            phone=phone,
            avatar_url=avatar,
        )
        callback_html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body>
    <script>
        const user = {{
            name: {json.dumps(customer['name'])},
            phone: {json.dumps(customer['phone'])},
            address: {json.dumps(customer['address'])},
            zalo_id: {json.dumps(customer.get('zalo_id', ''))},
            avatar_url: {json.dumps(customer.get('avatar_url', ''))},
            zalo_url: {json.dumps(customer.get('zaloUrl', ''))},
            zalo_group_id: {json.dumps(customer.get('zalo_group_id', ''))},
            group_zalo_url: {json.dumps(customer.get('group_zalo_url', ''))}
        }};
        localStorage.setItem("public_customer_info", JSON.stringify(user));
        let targetUrl = window.location.pathname.split("/api/")[0] || "/";
        window.location.href = targetUrl;
    </script>
</body>
</html>"""
        return Response(callback_html, status=200, content_type="text/html; charset=utf-8")

    @app.get("/api/public/products")
    @app.get(f"{admin_path}/api/public/products")
    def public_products():
        # Preserve the legacy public catalog fields during the route migration.
        vietnam_now = datetime.now(timezone(timedelta(hours=7)))
        lunar_day, lunar_month, lunar_year, is_leap_month = solar_to_vietnamese_lunar(
            vietnam_now.date()
        )
        (
            days_until_reminder,
            reminder_day,
            reminder_month,
            reminder_year,
            reminder_is_leap_month,
        ) = next_preorder_lunar_date(vietnam_now.date())
        store = current_app.extensions["qltpchay.store"]
        all_products = store.get_products()
        sales_stats = store.get_product_sales_stats()
        products = [
            {
                "id": product["id"],
                "name": product["name"],
                "category": product["category"],
                "unit": product["unit"],
                "default_sale_unit": product.get("default_sale_unit") or product["unit"],
                "sale_price": product["sale_price"],
                "current_stock": product.get("current_stock", 0),
                "is_low_stock": bool(product.get("is_low_stock", False)),
                "incoming_open_purchases": product.get("incoming_open_purchases", 0),
                "sold_count": sales_stats.get(product["id"], 0),
                "images": product["images"],
                "details": product["details"],
                "recipe": product.get("recipe", ""),
                "note": product.get("note", ""),
                "unit_conversions": product.get("unit_conversions", []),
                "min_unit": get_product_min_unit(product),
            }
            for product in all_products
            if product.get("is_public", 1) and not product.get("is_deleted", 0)
        ]
        config = current_app.config["SYSTEM_CONFIG"]
        public_web = config.get("public_web", {})
        zalo = config.get("zalo_login", {})
        return jsonify(
            {
                "products": products,
                "lunar_calendar": {
                    "day": lunar_day,
                    "month": lunar_month,
                    "year": lunar_year,
                    "is_leap_month": is_leap_month,
                    "days_until_reminder": days_until_reminder,
                    "show_preorder_reminder": days_until_reminder <= PREORDER_REMINDER_WINDOW_DAYS,
                    "reminder_window_days": PREORDER_REMINDER_WINDOW_DAYS,
                    "next_reminder": {
                        "day": reminder_day,
                        "month": reminder_month,
                        "year": reminder_year,
                        "is_leap_month": reminder_is_leap_month,
                    },
                },
                "settings": {
                    **public_web,
                    "require_zalo_login": bool(zalo.get("require_zalo_login", True)),
                    "seller_zalo_url": str(zalo.get("seller_zalo_url", "")).strip(),
                    "order_note_shipping": str(
                        zalo.get("order_note_shipping", "Chưa bao gồm chi phí vận chuyển")
                    ).strip(),
                    "zalo_confirm_template": str(zalo.get("zalo_confirm_template", "")).strip(),
                },
            }
        )

    @app.get("/api/products")
    @app.get(f"{admin_path}/api/products")
    def get_products():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"products": store.get_products(), "summary": store.get_summary()})

    @app.post("/api/products")
    @app.post(f"{admin_path}/api/products")
    def create_product():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.create_product(
                name=payload.get("name"),
                category=payload.get("category"),
                unit=payload.get("unit"),
                price=payload.get("price", 0),
                sale_price=payload.get("sale_price"),
                low_stock_threshold=payload.get("low_stock_threshold", 5),
                shelf_life_days=payload.get("shelf_life_days"),
                storage_life_days=payload.get("storage_life_days"),
                images=payload.get("images"),
                details=payload.get("details"),
                recipe=payload.get("recipe"),
                note=payload.get("note", ""),
                actor=current_actor_name(),
                unit_conversions=payload.get("unit_conversions"),
                default_purchase_unit=payload.get("default_purchase_unit"),
                default_sale_unit=payload.get("default_sale_unit"),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã thêm sản phẩm.",
            "product": product,
            "summary": store.get_summary(),
        }), 201

    @app.put("/api/products/<int:product_id>")
    @app.put(f"{admin_path}/api/products/<int:product_id>")
    def update_product(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.update_product(
                product_id=product_id,
                name=payload.get("name"),
                category=payload.get("category"),
                unit=payload.get("unit"),
                price=payload.get("price", 0),
                sale_price=payload.get("sale_price"),
                low_stock_threshold=payload.get("low_stock_threshold", 5),
                shelf_life_days=payload.get("shelf_life_days"),
                storage_life_days=payload.get("storage_life_days"),
                images=payload.get("images"),
                details=payload.get("details"),
                recipe=payload.get("recipe"),
                note=payload.get("note"),
                is_public=payload.get("is_public"),
                actor=payload.get("actor") or current_actor_name(),
                unit_conversions=payload.get("unit_conversions"),
                default_purchase_unit=payload.get("default_purchase_unit"),
                default_sale_unit=payload.get("default_sale_unit"),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã cập nhật sản phẩm.",
            "product": product,
            "summary": store.get_summary(),
        })

    @app.delete("/api/products/<int:product_id>")
    @app.delete(f"{admin_path}/api/products/<int:product_id>")
    def delete_product(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            deleted = store.delete_product(product_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã chuyển sản phẩm sang danh mục đã xóa.",
            "deleted": deleted,
            "summary": store.get_summary(),
        })

    # Issue #182: preserve the legacy product price and restore endpoint contracts.
    @app.put("/api/products/<int:product_id>/price")
    @app.put(f"{admin_path}/api/products/<int:product_id>/price")
    def update_product_price(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.update_product_price(
                product_id,
                payload.get("price", 0),
                actor=payload.get("actor") or current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã cập nhật giá nhập.",
            "product": product,
            "summary": store.get_summary(),
        })

    @app.put("/api/products/<int:product_id>/sale-price")
    @app.put(f"{admin_path}/api/products/<int:product_id>/sale-price")
    def update_product_sale_price(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.update_product_sale_price(
                product_id,
                payload.get("sale_price", 0),
                actor=payload.get("actor") or current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã cập nhật giá bán.",
            "product": product,
            "summary": store.get_summary(),
        })

    @app.post("/api/products/<int:product_id>/restore")
    @app.post(f"{admin_path}/api/products/<int:product_id>/restore")
    def restore_product(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.restore_product(product_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã khôi phục sản phẩm.",
            "product": product,
            "summary": store.get_summary(),
        })

    @app.post("/api/products/images/upload")
    @app.post(f"{admin_path}/api/products/images/upload")
    def upload_product_image():
        # Issue #182: keep the legacy raw-binary upload contract and isolated image root.
        try:
            filename = request.args.get("filename", "image.jpg")
            extension = Path(filename).suffix
            if extension.lower() not in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"}:
                extension = ".jpg"
            payload = request.get_data(cache=False)
            if extension.lower() != ".svg":
                payload, optimized_extension = resize_image_bytes(payload, max_dim=1024)
                if optimized_extension:
                    extension = optimized_extension
            unique_name = f"{uuid.uuid4().hex}{extension}"
            image_directory = Path(current_app.config["IMAGE_ROOT"]) / "products"
            image_directory.mkdir(parents=True, exist_ok=True)
            (image_directory / unique_name).write_bytes(payload)
        except Exception as error:
            log_error("Product image upload failed", exc_info=True)
            return jsonify({"error": str(error)}), 400
        return jsonify({"url": f"/images/products/{unique_name}"})

    @app.post("/api/products/<int:product_id>/change-base-unit")
    @app.post("/api/admin/products/<int:product_id>/change-base-unit")
    @app.post(f"{admin_path}/api/products/<int:product_id>/change-base-unit")
    @app.post(f"{admin_path}/api/admin/products/<int:product_id>/change-base-unit")
    def change_product_base_unit(product_id: int):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            product = store.change_product_base_unit(
                product_id=product_id,
                new_unit=payload.get("new_unit"),
                conversion_rate=payload.get("conversion_rate"),
                add_old_unit_to_conversions=bool(payload.get("add_old_unit_to_conversions", True)),
                default_purchase_unit=payload.get("default_purchase_unit"),
                default_sale_unit=payload.get("default_sale_unit"),
                actor=payload.get("actor") or current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": f"Đã chuyển đổi đơn vị chính thành công sang '{product.get('unit')}'.",
            "product": product,
            "summary": store.get_summary(),
        })

    @app.post("/api/products/<int:product_id>/sync-batch-expiry")
    @app.post(f"{admin_path}/api/products/<int:product_id>/sync-batch-expiry")
    def sync_product_batch_expiry(product_id: int):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.sync_product_batch_expiry(
                product_id=product_id,
                shelf_life_days=payload.get("shelf_life_days"),
                storage_life_days=payload.get("storage_life_days"),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.delete("/api/admin/products/<int:product_id>/hard")
    @app.delete(f"{admin_path}/api/admin/products/<int:product_id>/hard")
    def hard_delete_product(product_id: int):
        # Issue #182: legacy admin mutations apply login gate, then require Master Admin.
        if current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            auth_error = require_authenticated_session()
            if auth_error is not None:
                return auth_error
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            deleted = store.hard_delete_product(product_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(deleted)

    # Issue #182: Keep destructive master-data deletion restricted to Master Admin.
    @app.delete("/api/admin/customers/<customer_id>/hard")
    @app.delete(f"{admin_path}/api/admin/customers/<customer_id>/hard")
    def hard_delete_customer(customer_id: str):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            deleted = store.hard_delete_customer(customer_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(deleted)

    @app.delete("/api/admin/suppliers/<supplier_id>/hard")
    @app.delete(f"{admin_path}/api/admin/suppliers/<supplier_id>/hard")
    def hard_delete_supplier(supplier_id: str):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            deleted = store.hard_delete_supplier(supplier_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(deleted)

    @app.get("/api/admin/public-web-config")
    @app.get(f"{admin_path}/api/admin/public-web-config")
    def get_admin_public_web_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        return jsonify({
            "public_web": config.get("public_web", {}),
            "zalo_login": config.get("zalo_login", {}),
        })

    # Issue #182: Preserve the legacy public access contract for Zalo group management.
    @app.get("/api/admin/zalo-groups")
    @app.get(f"{admin_path}/api/admin/zalo-groups")
    def get_zalo_groups():
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"zalo_groups": store.get_zalo_groups()})

    @app.post("/api/admin/zalo-groups")
    @app.post(f"{admin_path}/api/admin/zalo-groups")
    def save_zalo_group():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        group_id = str(payload.get("id") or "").strip()
        name = str(payload.get("name") or "").strip()
        zalo_url = str(payload.get("zalo_url") or "").strip()
        if not group_id:
            group_id = f"zg_{secrets.token_hex(4)}"
        if not name:
            return jsonify({"error": "Tên nhóm là bắt buộc."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            group = store.upsert_zalo_group(group_id, name, zalo_url, is_active=1)
        except Exception as error:
            log_error("Zalo group save failed.", exc_info=True)
            return jsonify({"error": str(error)}), 500
        return jsonify({"message": "Đã lưu nhóm Zalo.", "zalo_group": group})

    @app.delete("/api/admin/zalo-groups/<group_id>")
    @app.delete(f"{admin_path}/api/admin/zalo-groups/<group_id>")
    def delete_zalo_group(group_id: str):
        store = current_app.extensions["qltpchay.store"]
        try:
            store.delete_zalo_group(group_id)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({"message": "Đã xóa nhóm Zalo."})

    @app.get("/api/admin/mail-config")
    @app.get(f"{admin_path}/api/admin/mail-config")
    def get_admin_mail_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        return jsonify({
            "mail": _public_mail_config(config.get("mail")),
            "environment": APP_ENV,
        })

    @app.get("/api/admin/legacy-audit")
    @app.get(f"{admin_path}/api/admin/legacy-audit")
    def get_admin_legacy_audit():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify(store.get_legacy_data_audit())

    # Issue #182: Keep configuration writes behind Master Admin and persist the selected runtime config.
    @app.put("/api/admin/mail-config")
    @app.put(f"{admin_path}/api/admin/mail-config")
    def update_admin_mail_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        if config is None:
            return jsonify({"error": "Hệ thống chưa tải cấu hình."}), 500
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Cấu hình mail không hợp lệ."}), 400
        recipients = payload.get("to_emails", [])
        if not isinstance(recipients, list):
            return jsonify({"error": "Danh sách người nhận không hợp lệ."}), 400
        try:
            smtp_port = int(payload.get("smtp_port") or 587)
        except (TypeError, ValueError):
            return jsonify({"error": "Cổng SMTP phải là số từ 1 đến 65535."}), 400
        if not 1 <= smtp_port <= 65535:
            return jsonify({"error": "Cổng SMTP phải là số từ 1 đến 65535."}), 400
        use_tls = bool(payload.get("use_tls"))
        use_ssl = bool(payload.get("use_ssl"))
        if use_tls and use_ssl:
            return jsonify({"error": "Chỉ chọn một chế độ bảo mật: STARTTLS hoặc SSL/TLS."}), 400
        mail_config = config.setdefault("mail", {})
        raw_mail_config = {
            "enabled": bool(payload.get("enabled")),
            "smtp_host": str(payload.get("smtp_host") or "").strip(),
            "smtp_port": smtp_port,
            "username": str(payload.get("username") or "").strip(),
            "password": str(payload.get("password") or mail_config.get("password") or ""),
            "from_email": str(payload.get("from_email") or "").strip(),
            "to_emails": recipients,
            "use_tls": use_tls,
            "use_ssl": use_ssl,
            "subject_prefix": str(payload.get("subject_prefix") or "").strip(),
        }
        normalized = _normalize_mail_config(raw_mail_config, raw_mail_config)
        config_path = Path(config.get("config_path") or CONFIG_PATH)
        try:
            save_system_config({**config, "mail": normalized}, config_path=config_path)
        except Exception:
            log_error("Master Admin mail configuration save failed.", exc_info=True)
            return jsonify({"error": "Không lưu được cấu hình gửi mail."}), 500
        mail_config.clear()
        mail_config.update(normalized)
        actor = current_actor_name() or "unknown"
        log_info(f"Master Admin {actor} updated mail configuration.")
        return jsonify({
            "message": "Đã lưu cấu hình gửi mail.",
            "mail": _public_mail_config(mail_config),
            "environment": APP_ENV,
        })

    # Issue #200: Quản lý cấu hình kết nối AI (Master Admin) và quyền bật/tắt Trợ lý AI theo từng user
    def _public_ai_users(config_obj: dict) -> list[dict]:
        users_out = []
        for entry in (config_obj.get("users") or []):
            if not isinstance(entry, dict):
                continue
            uname = str(entry.get("username") or "").strip()
            if not uname:
                continue
            perms = [
                str(p or "").strip()
                for p in (entry.get("permissions") or [])
                if str(p or "").strip()
            ]
            users_out.append({
                "username": uname,
                "permissions": perms,
                "ai_enabled": AI_ASSISTANT_PERMISSION in set(perms),
            })
        return users_out

    @app.get("/api/admin/ai-config")
    @app.get(f"{admin_path}/api/admin/ai-config")
    def get_admin_ai_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        return jsonify({
            "ai": public_ai_config(config.get("ai")),
            "users": _public_ai_users(config),
            "environment": APP_ENV,
        })

    @app.put("/api/admin/ai-config")
    @app.put(f"{admin_path}/api/admin/ai-config")
    def update_admin_ai_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        if config is None:
            return jsonify({"error": "Hệ thống chưa tải cấu hình."}), 500
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Cấu hình Trợ lý AI không hợp lệ."}), 400
        provider = str(payload.get("provider") or "gemini").strip().lower()
        if provider not in {"gemini", "openai_compatible"}:
            return jsonify({"error": "Nhà cung cấp AI không hợp lệ (chỉ hỗ trợ gemini hoặc openai_compatible)."}), 400
        default_base_url = (
            "https://generativelanguage.googleapis.com/v1beta"
            if provider == "gemini"
            else "https://api.openai.com/v1"
        )
        raw_base_url = str(payload.get("base_url") or default_base_url).strip()
        try:
            validated_base_url = validate_ai_base_url(raw_base_url, allow_local=False)
        except ValueError as err:
            return jsonify({"error": str(err)}), 400
        model = str(payload.get("model") or "").strip()
        if not model:
            return jsonify({"error": "Tên model AI không được để trống."}), 400
        if provider == "gemini":
            model = normalize_ai_model_id(model)
        ai_config = config.setdefault("ai", {})
        clear_key = bool(payload.get("clear_api_key"))
        incoming_key = str(payload.get("api_key") or "").strip()
        effective_stored_key = "" if clear_key else (incoming_key or str(ai_config.get("api_key") or "").strip())
        raw_ai_config = {
            "enabled": bool(payload.get("enabled")),
            "provider": provider,
            "base_url": validated_base_url,
            "model": model,
            "api_key": effective_stored_key,
            "timeout_seconds": payload.get("timeout_seconds", ai_config.get("timeout_seconds", 35)),
            "max_actions_per_request": payload.get("max_actions_per_request", ai_config.get("max_actions_per_request", 10)),
            "allow_user_own_gemini_key": bool(
                payload.get("allow_user_own_gemini_key", ai_config.get("allow_user_own_gemini_key", False))
            ),
        }
        normalized = _normalize_ai_config(raw_ai_config, raw_ai_config)
        config_path = Path(config.get("config_path") or CONFIG_PATH)
        try:
            save_system_config({**config, "ai": normalized}, config_path=config_path)
        except Exception:
            log_error("Master Admin AI configuration save failed.", exc_info=True)
            return jsonify({"error": "Không lưu được cấu hình Trợ lý AI."}), 500
        ai_config.clear()
        ai_config.update(normalized)
        actor = current_actor_name() or "unknown"
        log_info(f"Master Admin {actor} updated AI configuration (provider={normalized['provider']}, model={normalized['model']}, enabled={normalized['enabled']}, allow_user_own={normalized['allow_user_own_gemini_key']}).")
        store = current_app.extensions["qltpchay.store"]
        store.record_ai_audit_event(
            event_type="ai_config_updated",
            actor_username=actor,
            actor_role="admin",
            summary=f"Cập nhật cấu hình AI: enabled={normalized['enabled']}, provider={normalized['provider']}, model={normalized['model']}, allow_own_key={normalized['allow_user_own_gemini_key']}",
        )
        return jsonify({
            "message": "Đã lưu cấu hình Trợ lý AI.",
            "ai": public_ai_config(ai_config),
            "users": _public_ai_users(config),
            "environment": APP_ENV,
        })

    @app.post("/api/admin/ai-config/test")
    @app.post(f"{admin_path}/api/admin/ai-config/test")
    def test_admin_ai_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        result = test_ai_connection(config.get("ai"))
        store = current_app.extensions["qltpchay.store"]
        store.record_ai_audit_event(
            event_type="ai_config_tested",
            actor_username=current_actor_name() or "admin",
            actor_role="admin",
            status="ok" if result.get("ok") else "failed",
            summary=str(result.get("message") or ""),
        )
        return jsonify({
            **result,
            "environment": APP_ENV,
        }), (200 if result.get("ok") else 400)

    @app.post("/api/admin/ai-config/models")
    @app.post(f"{admin_path}/api/admin/ai-config/models")
    def list_admin_ai_models():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu kiểm tra model không hợp lệ."}), 400
        config = current_app.config["SYSTEM_CONFIG"]
        current_ai = dict(config.get("ai") or {})
        provider = str(payload.get("provider") or current_ai.get("provider") or "gemini").strip().lower()
        if provider not in {"gemini", "openai_compatible"}:
            return jsonify({"error": "Nhà cung cấp AI không hợp lệ."}), 400
        default_base = (
            "https://generativelanguage.googleapis.com/v1beta"
            if provider == "gemini"
            else "https://api.openai.com/v1"
        )
        raw_base = str(payload.get("base_url") or current_ai.get("base_url") or default_base).strip()
        override_key = str(payload.get("api_key") or "").strip()
        probe_cfg = {**current_ai, "provider": provider, "base_url": raw_base}
        result = list_available_ai_models(probe_cfg, api_key_override=override_key)
        return jsonify({**result, "environment": APP_ENV}), (200 if result.get("ok") else 400)

    @app.put("/api/admin/ai-users")
    @app.put(f"{admin_path}/api/admin/ai-users")
    def update_admin_ai_users():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        if config is None:
            return jsonify({"error": "Hệ thống chưa tải cấu hình."}), 500
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("users"), list):
            return jsonify({"error": "Danh sách phân quyền user AI không hợp lệ."}), 400
        desired_by_username: dict[str, bool] = {}
        for item in payload["users"]:
            if not isinstance(item, dict):
                continue
            uname = str(item.get("username") or "").strip()
            if uname:
                desired_by_username[uname] = bool(item.get("ai_enabled"))
        updated_users = []
        for entry in (config.get("users") or []):
            if not isinstance(entry, dict):
                continue
            user_copy = dict(entry)
            uname = str(user_copy.get("username") or "").strip()
            perms = [
                str(p or "").strip()
                for p in (user_copy.get("permissions") or [])
                if str(p or "").strip()
            ]
            if uname in desired_by_username:
                perms = [p for p in perms if p != AI_ASSISTANT_PERMISSION]
                if desired_by_username[uname]:
                    perms.append(AI_ASSISTANT_PERMISSION)
            user_copy["permissions"] = sorted(set(perms))
            updated_users.append(user_copy)
        config_path = Path(config.get("config_path") or CONFIG_PATH)
        try:
            save_system_config({**config, "users": updated_users}, config_path=config_path)
        except Exception:
            log_error("Master Admin AI user permissions save failed.", exc_info=True)
            return jsonify({"error": "Không lưu được phân quyền Trợ lý AI cho người dùng."}), 500
        config["users"] = updated_users
        current_app.extensions["qltpchay.admin_sessions"].sync_user_permissions(updated_users)
        actor = current_actor_name() or "unknown"
        log_info(f"Master Admin {actor} updated AI assistant user permissions.")
        store = current_app.extensions["qltpchay.store"]
        store.record_ai_audit_event(
            event_type="ai_user_permission_updated",
            actor_username=actor,
            actor_role="admin",
            summary=f"Cập nhật quyền AI cho {len(desired_by_username)} tài khoản.",
            details={"changes": desired_by_username},
        )
        return jsonify({
            "message": "Đã cập nhật quyền sử dụng Trợ lý AI theo từng tài khoản.",
            "users": _public_ai_users(config),
            "environment": APP_ENV,
        })

    # #Issue202: Master Admin phê duyệt tài khoản Gemini cá nhân & giám sát User Activity / AI Audit
    @app.get("/api/admin/ai-credentials")
    @app.get(f"{admin_path}/api/admin/ai-credentials")
    def list_admin_ai_credentials():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        status_filter = str(request.args.get("status") or "").strip() or None
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"credentials": store.list_ai_user_credentials(status=status_filter)})

    @app.post("/api/admin/ai-credentials/<username>/review")
    @app.post(f"{admin_path}/api/admin/ai-credentials/<username>/review")
    def review_admin_ai_credential(username: str):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu phê duyệt không hợp lệ."}), 400
        decision = str(payload.get("decision") or "").strip().lower()
        note = str(payload.get("note") or "").strip()
        actor = current_actor_name() or "admin"
        store = current_app.extensions["qltpchay.store"]
        try:
            updated = store.review_ai_user_credential(
                username=username,
                decision=decision,
                reviewed_by=actor,
                review_note=note,
            )
        except ValueError as err:
            return jsonify({"error": str(err)}), 400
        store.record_ai_audit_event(
            event_type=f"user_credential_{decision}",
            actor_username=actor,
            actor_role="admin",
            target_username=username,
            summary=f"Admin {decision} tài khoản Gemini cá nhân của {username}" + (f" ({note})" if note else ""),
        )
        decision_vi = {"approved": "phê duyệt", "rejected": "từ chối", "revoked": "thu hồi"}.get(decision, decision)
        return jsonify({
            "message": f"Đã {decision_vi} tài khoản Gemini cá nhân của '{username}'.",
            "credential": updated,
        })

    @app.get("/api/admin/ai-audit")
    @app.get(f"{admin_path}/api/admin/ai-audit")
    def get_admin_ai_audit():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        username_filter = str(request.args.get("username") or "").strip() or None
        event_type_filter = str(request.args.get("event_type") or "").strip() or None
        from_date = str(request.args.get("from_date") or "").strip() or None
        to_date = str(request.args.get("to_date") or "").strip() or None
        try:
            limit = int(request.args.get("limit", "50"))
        except ValueError:
            limit = 50
        store = current_app.extensions["qltpchay.store"]
        return jsonify({
            "usage_summary": store.get_ai_user_usage_summary(from_date=from_date, to_date=to_date),
            "credentials": store.list_ai_user_credentials(),
            "audit_events": store.list_ai_audit_events(
                limit=limit,
                username=username_filter,
                event_type=event_type_filter,
                from_date=from_date,
                to_date=to_date,
            ),
            "activity_logs": store.list_ai_assistant_logs(
                limit=limit,
                username=username_filter,
                from_date=from_date,
                to_date=to_date,
            ),
        })

    @app.put("/api/admin/public-web-config")
    @app.put(f"{admin_path}/api/admin/public-web-config")
    def update_admin_public_web_config():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Cấu hình Public Web không hợp lệ."}), 400
        config = current_app.config["SYSTEM_CONFIG"]
        current_public_web = config.get("public_web", {})
        if not isinstance(current_public_web, dict):
            current_public_web = {}
        updated_public_web = {**current_public_web, **payload}
        normalized = _normalize_public_web_config(updated_public_web)
        config_path = Path(config.get("config_path") or CONFIG_PATH)
        try:
            save_system_config(
                {**config, "public_web": normalized},
                config_path=config_path,
            )
        except Exception:
            log_error("Master Admin Public Web configuration save failed.", exc_info=True)
            return jsonify({"error": "Không lưu được cấu hình Public Web."}), 500
        config["public_web"] = normalized
        log_info(f"Master Admin {current_actor_name()} updated Public Web configuration.")
        return jsonify({
            "message": "Đã lưu cấu hình Public Web.",
            "public_web": normalized,
        })

    @app.post("/api/admin/test-mail")
    @app.post(f"{admin_path}/api/admin/test-mail")
    def test_admin_mail():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        mail_config = current_app.config["SYSTEM_CONFIG"].get("mail", {})
        tested_at = datetime.now().astimezone().isoformat(timespec="seconds")
        recipients = [
            str(email or "").strip()
            for email in (mail_config.get("to_emails") or [])
            if str(email or "").strip()
        ]
        security = (
            "SSL/TLS" if mail_config.get("use_ssl")
            else "STARTTLS" if mail_config.get("use_tls")
            else "Không mã hóa"
        )
        diagnostics = {
            "tested_at": tested_at,
            "environment": APP_ENV,
            "smtp_host": str(mail_config.get("smtp_host") or "").strip(),
            "smtp_port": int(mail_config.get("smtp_port") or 587),
            "security": security,
            "from_email": str(mail_config.get("from_email") or "").strip(),
            "to_emails": recipients,
            "recipient_count": len(recipients),
        }
        try:
            mail_result = send_mail_notification(
                mail_config=mail_config,
                subject="Kiểm tra gửi mail từ Master Admin",
                body=(
                    "Đây là email kiểm tra gửi từ màn Master Admin của ứng dụng.\n"
                    "Nếu nhận được email này, cấu hình gửi mail hiện tại đang hoạt động."
                ),
            )
        except Exception:
            actor = current_actor_name() or "unknown"
            log_error(f"Master Admin mail test failed for {actor}.", exc_info=True)
            return jsonify({
                "error": "Không gửi được email thử. Hãy kiểm tra cấu hình SMTP và log máy chủ.",
                "result": {**diagnostics, "status": "failed"},
            }), 502
        if mail_result.get("skipped"):
            reason = mail_result.get("reason")
            message = (
                "Gửi mail đang bị tắt trong cấu hình."
                if reason == "disabled"
                else "Cấu hình mail còn thiếu máy chủ SMTP, địa chỉ gửi hoặc người nhận."
            )
            return jsonify({
                "error": message,
                "skipped": True,
                "result": {**diagnostics, "status": "skipped"},
            }), 400
        recipient_count = int(mail_result.get("recipient_count") or 0)
        actor = current_actor_name() or "unknown"
        log_info(f"Master Admin {actor} sent a test email to {recipient_count} configured recipient(s).")
        return jsonify({
            "message": "Máy chủ SMTP đã nhận email thử.",
            "recipient_count": recipient_count,
            "result": {
                **diagnostics,
                "status": "sent",
                "recipient_count": recipient_count,
            },
        })

    # Issue #182: Preserve Master Admin audit repair and manual-link contracts.
    @app.post("/api/admin/legacy-audit/apply-safe-fixes")
    @app.post(f"{admin_path}/api/admin/legacy-audit/apply-safe-fixes")
    def apply_legacy_audit_safe_fixes():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        result = store.apply_safe_legacy_fixes(actor=current_actor_name())
        return jsonify({
            "message": result["message"],
            "counts": result["counts"],
            "audit": result["audit"],
        })

    @app.post("/api/admin/legacy-audit/link-purchase-receipt")
    @app.post(f"{admin_path}/api/admin/legacy-audit/link-purchase-receipt")
    def link_legacy_purchase_receipt():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.attach_purchase_receipt_code(
                payload.get("purchase_id", ""),
                payload.get("receipt_code", ""),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchase": result["purchase"],
            "purchases": result["purchases"],
            "audit": result["audit"],
            "summary": store.get_summary(),
        })

    @app.post("/api/admin/legacy-audit/link-purchase-source")
    @app.post(f"{admin_path}/api/admin/legacy-audit/link-purchase-source")
    def link_legacy_purchase_source():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.attach_purchase_source_cart(
                payload.get("purchase_id", ""),
                payload.get("cart_id", ""),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchase": result["purchase"],
            "purchases": result["purchases"],
            "audit": result["audit"],
            "summary": store.get_summary(),
        })

    # Issue #182: Preserve feature gate and actor context for locked document edits.
    @app.post("/api/admin/orders/edit-locked")
    @app.post(f"{admin_path}/api/admin/orders/edit-locked")
    def admin_edit_locked_order():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        if not config.get("EnableAdminLockedEdit", False):
            return jsonify({
                "error": "Tính năng Master Admin sửa chứng từ đã khóa đang bị tắt trong cấu hình hệ thống."
            }), 400
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        cart = payload.get("cart") or {}
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.admin_edit_locked_order(
                cart_id=str(cart.get("id") or ""),
                cart_payload=cart,
                admin_edit_reason=str(payload.get("adminEditReason") or ""),
                actor_username=current_actor_name(),
                actor_role="admin",
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.post("/api/admin/purchases/edit-locked")
    @app.post(f"{admin_path}/api/admin/purchases/edit-locked")
    def admin_edit_locked_purchase():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        if not config.get("EnableAdminLockedEdit", False):
            return jsonify({
                "error": "Tính năng Master Admin sửa chứng từ đã khóa đang bị tắt trong cấu hình hệ thống."
            }), 400
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        purchase = payload.get("purchase") or {}
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.admin_edit_locked_purchase(
                purchase_id=str(purchase.get("id") or ""),
                purchase_payload=purchase,
                admin_edit_reason=str(payload.get("adminEditReason") or ""),
                actor_username=current_actor_name(),
                actor_role="admin",
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    # Issue #182: Keep import formats and restore responses compatible while using the selected store.
    @app.post("/api/admin/import/<entity_type>")
    @app.post(f"{admin_path}/api/admin/import/<entity_type>")
    def import_master_data(entity_type: str):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        if entity_type not in {"products", "customers", "suppliers"}:
            return jsonify({"error": "Không tìm thấy API admin."}), 404
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        try:
            _validate_import_entity_match(entity_type, payload)
            import_format = str(payload.get("format") or "json").strip().lower()
            if import_format == "json":
                records = payload.get("records", [])
            elif import_format == "csv":
                records = _parse_master_csv_records(
                    entity_type,
                    str(payload.get("content") or ""),
                )
            else:
                raise ValueError("Định dạng import không hợp lệ. Chỉ hỗ trợ json/csv.")
            if not isinstance(records, list):
                raise ValueError("Dữ liệu import không hợp lệ.")
            if not records:
                raise ValueError("File import không có bản ghi hợp lệ.")
            store = current_app.extensions["qltpchay.store"]
            result = store.import_master_data(
                entity_type,
                records,
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã import dữ liệu master.",
            "result": result,
            "summary": store.get_summary(),
        })

    # Pha 2: Manager Operations Portal endpoints
    @app.post("/api/admin/operations/preview")
    @app.post(f"{admin_path}/api/admin/operations/preview")
    def preview_operations_portal():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        try:
            op_type = str(payload.get("operation_type") or "products").strip().lower()
            import_format = str(payload.get("format") or "json").strip().lower()
            if import_format == "json":
                records = payload.get("records", [])
            elif import_format == "csv":
                records = _parse_master_csv_records(
                    "products",
                    str(payload.get("content") or ""),
                )
            else:
                raise ValueError("Định dạng dữ liệu không hợp lệ. Chỉ hỗ trợ json/csv.")
            store = current_app.extensions["qltpchay.store"]
            preview = store.preview_operations_batch(records, operation_type=op_type)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(preview)

    @app.post("/api/admin/operations/commit")
    @app.post(f"{admin_path}/api/admin/operations/commit")
    def commit_operations_portal():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        try:
            op_type = str(payload.get("operation_type") or "products").strip().lower()
            import_format = str(payload.get("format") or "json").strip().lower()
            if import_format == "json":
                records = payload.get("records", [])
            elif import_format == "csv":
                records = _parse_master_csv_records(
                    "products",
                    str(payload.get("content") or ""),
                )
            else:
                raise ValueError("Định dạng dữ liệu không hợp lệ. Chỉ hỗ trợ json/csv.")
            note = str(payload.get("note") or "").strip()
            store = current_app.extensions["qltpchay.store"]
            committed = store.commit_operations_batch(
                records,
                operation_type=op_type,
                actor=current_actor_name(),
                note=note,
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": f"Đã thực thi đợt vận hành {committed['batch_code']}.",
            **committed,
        })

    @app.get("/api/admin/operations/history")
    @app.get(f"{admin_path}/api/admin/operations/history")
    def get_operations_portal_history():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        raw_limit = request.args.get("limit", "30")
        try:
            limit = int(raw_limit)
        except ValueError:
            limit = 30
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"history": store.list_operations_batch_history(limit=limit)})

    # #Issue201: Trợ lý AI vận hành (Text + Ảnh, 2 bước Plan -> Confirm -> Execute, RBAC theo user)
    def require_ai_assistant_session():
        session, expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=True,
        )
        if not session:
            msg = "Phiên đăng nhập đã hết hạn." if expired else "Vui lòng đăng nhập để sử dụng Trợ lý AI."
            return None, (jsonify({"error": msg}), 401)
        config = current_app.config["SYSTEM_CONFIG"]
        role = str(session.get("role") or "user")
        perms = session.get("permissions") or []
        if not user_can_use_ai_assistant(ai_config=config.get("ai"), role=role, permissions=perms):
            return None, (jsonify({"error": "Trợ lý AI đang tắt hoặc tài khoản của bạn chưa được cấp quyền sử dụng Trợ lý AI."}), 403)
        return session, None

    # #Issue202: User tự đăng ký / cập nhật tài khoản Gemini cá nhân (chờ Master Admin duyệt)
    @app.get("/api/ai/my-credential")
    @app.get(f"{admin_path}/api/ai/my-credential")
    def get_my_ai_credential():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        allow_own = bool((config.get("ai") or {}).get("allow_user_own_gemini_key", False))
        username = str(session.get("username") or "").strip()
        store = current_app.extensions["qltpchay.store"]
        cred = store.get_ai_user_credential(username, include_secret=False)
        return jsonify({
            "allow_user_own_gemini_key": allow_own,
            "credential": cred,
        })

    @app.put("/api/ai/my-credential")
    @app.put(f"{admin_path}/api/ai/my-credential")
    def upsert_my_ai_credential():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        allow_own = bool((config.get("ai") or {}).get("allow_user_own_gemini_key", False))
        if not allow_own:
            return jsonify({"error": "Master Admin chưa bật tính năng cho phép dùng tài khoản Gemini cá nhân."}), 403
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu đăng ký tài khoản Gemini không hợp lệ."}), 400
        account_label = str(payload.get("account_label") or "").strip()
        model = normalize_ai_model_id(str(payload.get("model") or "gemini-2.5-flash").strip())
        raw_api_key = str(payload.get("api_key") or "").strip()
        username = str(session.get("username") or "").strip()
        role = str(session.get("role") or "user")
        store = current_app.extensions["qltpchay.store"]
        existing = store.get_ai_user_credential(username, include_secret=True)

        if not account_label:
            if existing and existing.get("account_label"):
                account_label = str(existing.get("account_label") or "").strip()
            else:
                return jsonify({"error": "Vui lòng nhập email hoặc tên tài khoản Google Gemini của bạn."}), 400

        if not raw_api_key:
            # #Issue204: Cho phép đổi model mà không phải dán lại API key đã lưu (giữ trạng thái duyệt nếu không đổi tài khoản)
            if not existing or not existing.get("encrypted_api_key"):
                return jsonify({"error": "API Key Gemini cá nhân không hợp lệ (quá ngắn hoặc để trống)."}), 400
            same_label = account_label.lower() == str(existing.get("account_label") or "").strip().lower()
            saved = store.upsert_ai_user_credential(
                username=username,
                account_label=account_label,
                model=model,
                encrypted_api_key=str(existing.get("encrypted_api_key") or ""),
                key_hint=str(existing.get("key_hint") or ""),
                provider="gemini",
                preserve_approval=same_label,
            )
            store.record_ai_audit_event(
                event_type="user_credential_model_updated" if same_label else "user_credential_submitted",
                actor_username=username,
                actor_role=role,
                target_username=username,
                key_source="user_own",
                summary=f"User {username} cập nhật model Gemini cá nhân sang '{model}'.",
            )
            msg = (
                f"Đã cập nhật model Gemini cá nhân sang '{model}'."
                if same_label
                else "Đã gửi cập nhật tài khoản Gemini cá nhân chờ Master Admin phê duyệt."
            )
            return jsonify({"message": msg, "credential": saved})

        if len(raw_api_key) < 12:
            return jsonify({"error": "API Key Gemini cá nhân không hợp lệ (quá ngắn hoặc để trống)."}), 400

        encrypted = encrypt_ai_secret(raw_api_key)
        hint = mask_api_key(raw_api_key)
        saved = store.upsert_ai_user_credential(
            username=username,
            account_label=account_label,
            model=model,
            encrypted_api_key=encrypted,
            key_hint=hint,
            provider="gemini",
        )
        store.record_ai_audit_event(
            event_type="user_credential_submitted",
            actor_username=username,
            actor_role=role,
            target_username=username,
            key_source="user_own",
            summary=f"User {username} đăng ký tài khoản Gemini cá nhân ({account_label}, {hint}, model={model}) chờ Admin duyệt.",
        )
        return jsonify({
            "message": "Đã gửi đăng ký tài khoản Gemini cá nhân. Vui lòng chờ Master Admin phê duyệt trước khi sử dụng.",
            "credential": saved,
        })

    @app.post("/api/ai/my-credential/models")
    @app.post(f"{admin_path}/api/ai/my-credential/models")
    def list_my_ai_credential_models():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        allow_own = bool((config.get("ai") or {}).get("allow_user_own_gemini_key", False))
        if not allow_own:
            return jsonify({"error": "Master Admin chưa bật tính năng dùng tài khoản Gemini cá nhân."}), 403
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu kiểm tra model không hợp lệ."}), 400
        username = str(session.get("username") or "").strip()
        try:
            check_ai_rate_limit(username)
        except ValueError as err:
            return jsonify({"error": str(err)}), 429
        raw_api_key = str(payload.get("api_key") or "").strip()
        store = current_app.extensions["qltpchay.store"]
        existing = store.get_ai_user_credential(username, include_secret=True)
        if not raw_api_key and existing and existing.get("encrypted_api_key"):
            raw_api_key = decrypt_ai_secret(str(existing.get("encrypted_api_key") or ""))
        if not raw_api_key:
            return jsonify({"error": "Vui lòng nhập API Key Gemini cá nhân hoặc lưu kết nối trước khi tải danh sách model."}), 400
        probe_model = normalize_ai_model_id(
            str(payload.get("model") or (existing or {}).get("model") or "gemini-2.5-flash")
        )
        result = list_available_ai_models(
            {
                "provider": "gemini",
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": probe_model,
                "timeout_seconds": 20,
            },
            api_key_override=raw_api_key,
        )
        return jsonify(result), (200 if result.get("ok") else 400)

    @app.delete("/api/ai/my-credential")
    @app.delete(f"{admin_path}/api/ai/my-credential")
    def delete_my_ai_credential():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        username = str(session.get("username") or "").strip()
        role = str(session.get("role") or "user")
        store = current_app.extensions["qltpchay.store"]
        deleted = store.delete_ai_user_credential(username)
        if deleted:
            store.record_ai_audit_event(
                event_type="user_credential_deleted",
                actor_username=username,
                actor_role=role,
                target_username=username,
                key_source="user_own",
                summary=f"User {username} đã gỡ bỏ tài khoản Gemini cá nhân.",
            )
        return jsonify({"message": "Đã gỡ tài khoản Gemini cá nhân.", "deleted": deleted})

    @app.post("/api/ai/plan")
    @app.post(f"{admin_path}/api/ai/plan")
    def create_ai_assistant_plan():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu yêu cầu không hợp lệ."}), 400
        prompt_text = str(payload.get("prompt") or "").strip()
        raw_images = payload.get("images") or []
        key_mode = str(payload.get("key_mode") or "auto").strip().lower()
        if not prompt_text and not raw_images:
            return jsonify({"error": "Vui lòng nhập yêu cầu hoặc đính kèm ít nhất 1 ảnh."}), 400
        if len(prompt_text) > 4000:
            return jsonify({"error": "Yêu cầu quá dài (tối đa 4.000 ký tự)."}), 400

        username = str(session.get("username") or "").strip()
        role = str(session.get("role") or "user")
        perms = list(session.get("permissions") or [])
        config = current_app.config["SYSTEM_CONFIG"]
        ai_cfg = config.get("ai") or {}
        store = current_app.extensions["qltpchay.store"]

        try:
            check_ai_rate_limit(username)
            validated_images = validate_ai_images(raw_images)
            effective_ai_cfg, key_source = resolve_ai_runtime_for_user(
                ai_config=ai_cfg,
                store=store,
                username=username,
                key_mode=key_mode,
            )
            context = build_store_context_for_ai(store)
            can_adjust = role == "admin" or "inventory_adjust_manage" in set(perms)
            raw_plan = request_ai_action_plan(
                ai_config=effective_ai_cfg,
                prompt_text=prompt_text,
                images=validated_images,
                context=context,
                can_adjust_inventory=can_adjust,
            )
            enriched = validate_and_enrich_ai_plan(
                store=store,
                raw_plan=raw_plan,
                role=role,
                permissions=perms,
                max_actions=int(effective_ai_cfg.get("max_actions_per_request") or 10),
            )
            plan_id = create_ai_plan_id()
            status_val = "planned" if enriched["actions"] else "answered"
            store.create_ai_assistant_log(
                plan_id=plan_id,
                username=username,
                role=role,
                prompt_text=prompt_text,
                image_count=len(validated_images),
                assistant_reply=enriched["reply"],
                actions=enriched["actions"],
                status=status_val,
                key_source=key_source,
                provider=str(effective_ai_cfg.get("provider") or "gemini"),
                model=str(effective_ai_cfg.get("model") or ""),
            )
            has_blocked = any(not a.get("allowed") for a in enriched["actions"])
            store.record_ai_audit_event(
                event_type="ai_plan_blocked_rbac" if has_blocked else "ai_plan_created",
                actor_username=username,
                actor_role=role,
                plan_id=plan_id,
                key_source=key_source,
                status="warning" if has_blocked else "ok",
                summary=f"Phân tích AI ({len(enriched['actions'])} hành động, {len(validated_images)} ảnh, nguồn: {key_source})",
            )
        except ValueError as error:
            store.record_ai_audit_event(
                event_type="ai_plan_failed",
                actor_username=username,
                actor_role=role,
                status="failed",
                summary=str(error)[:300],
            )
            return jsonify({"error": str(error)}), 400
        except Exception:
            log_error("[Issue201] Unexpected error in /api/ai/plan", exc_info=True)
            store.record_ai_audit_event(
                event_type="ai_plan_failed",
                actor_username=username,
                actor_role=role,
                status="failed",
                summary="Lỗi kỹ thuật khi gọi Trợ lý AI.",
            )
            return jsonify({"error": "Không thể phân tích yêu cầu lúc này. Vui lòng thử lại."}), 500

        return jsonify({
            "plan_id": plan_id,
            "status": status_val,
            "key_source": key_source,
            "reply": enriched["reply"],
            "actions": enriched["actions"],
            "warnings": enriched["warnings"],
            "can_execute": enriched["can_execute"],
            "expires_in_seconds": AI_PLAN_TTL_SECONDS,
        })

    @app.post("/api/ai/execute")
    @app.post(f"{admin_path}/api/ai/execute")
    def execute_ai_assistant_plan():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu xác nhận không hợp lệ."}), 400
        plan_id = str(payload.get("plan_id") or "").strip()
        if not plan_id:
            return jsonify({"error": "Thiếu mã kế hoạch (plan_id)."}), 400
        store = current_app.extensions["qltpchay.store"]
        plan_record = store.get_ai_assistant_log(plan_id)
        username = str(session.get("username") or "").strip()
        role = str(session.get("role") or "user")
        try:
            outcome = execute_ai_action_plan(
                store=store,
                plan_record=plan_record,
                actor_username=username,
                role=role,
                permissions=list(session.get("permissions") or []),
            )
        except ValueError as error:
            store.record_ai_audit_event(
                event_type="ai_plan_failed",
                actor_username=username,
                actor_role=role,
                plan_id=plan_id,
                key_source=str((plan_record or {}).get("key_source") or ""),
                status="failed",
                summary=str(error)[:300],
            )
            return jsonify({"error": str(error)}), 400
        store.record_ai_audit_event(
            event_type="ai_plan_executed",
            actor_username=username,
            actor_role=role,
            plan_id=plan_id,
            key_source=str((plan_record or {}).get("key_source") or "system"),
            status="ok",
            summary=outcome.get("message") or "Đã thực thi kế hoạch AI.",
        )
        return jsonify({
            **outcome,
            "summary": store.get_summary(),
        })

    @app.post("/api/ai/cancel")
    @app.post(f"{admin_path}/api/ai/cancel")
    def cancel_ai_assistant_plan():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu không hợp lệ."}), 400
        plan_id = str(payload.get("plan_id") or "").strip()
        store = current_app.extensions["qltpchay.store"]
        plan_record = store.get_ai_assistant_log(plan_id)
        if not plan_record:
            return jsonify({"error": "Không tìm thấy kế hoạch cần hủy."}), 404
        username = str(session.get("username") or "").strip()
        role = str(session.get("role") or "user")
        if role != "admin" and plan_record.get("username") != username:
            return jsonify({"error": "Bạn không có quyền hủy kế hoạch của tài khoản khác."}), 403
        if plan_record.get("status") == "planned":
            store.update_ai_assistant_log_status(
                plan_id=plan_id,
                status="cancelled",
                result={"message": "Người dùng đã hủy kế hoạch."},
            )
            store.record_ai_audit_event(
                event_type="ai_plan_cancelled",
                actor_username=username,
                actor_role=role,
                plan_id=plan_id,
                key_source=str(plan_record.get("key_source") or "system"),
                status="cancelled",
                summary="Người dùng đã hủy kế hoạch Trợ lý AI.",
            )
        return jsonify({"plan_id": plan_id, "status": "cancelled", "message": "Đã hủy kế hoạch Trợ lý AI."})

    @app.get("/api/ai/history")
    @app.get(f"{admin_path}/api/ai/history")
    def get_ai_assistant_history():
        session, auth_error = require_ai_assistant_session()
        if auth_error is not None:
            return auth_error
        try:
            limit = int(request.args.get("limit", "25"))
        except ValueError:
            limit = 25
        store = current_app.extensions["qltpchay.store"]
        filter_user = None if session.get("role") == "admin" else str(session.get("username") or "").strip()
        return jsonify({"history": store.list_ai_assistant_logs(limit=limit, username=filter_user)})

    @app.post("/api/admin/restore")
    @app.post(f"{admin_path}/api/admin/restore")
    def restore_database():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        encoded = payload.get("content_base64", "")
        if not encoded:
            return jsonify({"error": "Thiếu file restore."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            raw_bytes = base64.b64decode(encoded)
            previous_backup = store.restore_database_from_bytes(raw_bytes)
        except (ValueError, base64.binascii.Error) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã restore database toàn hệ thống.",
            "previous_backup": Path(previous_backup).name,
        })

    @app.get("/api/admin/export/<entity_type>")
    @app.get(f"{admin_path}/api/admin/export/<entity_type>")
    def export_master_data(entity_type: str):
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        if entity_type not in {"products", "customers", "suppliers"}:
            return jsonify({"error": "Không tìm thấy tài nguyên."}), 404
        export_format = str(request.args.get("format", "json")).strip().lower()
        if export_format not in {"json", "csv"}:
            return jsonify({
                "error": "Định dạng export không hợp lệ. Chỉ hỗ trợ json/csv."
            }), 400
        store = current_app.extensions["qltpchay.store"]
        payload = store.export_master_data(entity_type)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        if export_format == "csv":
            body = _build_master_csv_bytes(entity_type, payload.get("records", []))
            content_type = "text/csv; charset=utf-8"
            filename = f"{entity_type}-master-{timestamp}.csv"
        else:
            body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
            content_type = "application/json; charset=utf-8"
            filename = f"{entity_type}-master-{timestamp}.json"
        response = Response(body, status=200, content_type=content_type)
        response.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    @app.get("/api/admin/backup")
    @app.get(f"{admin_path}/api/admin/backup")
    def download_database_backup():
        auth_error = require_admin_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        backup_path = store.create_database_backup()
        return send_file(
            backup_path,
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=Path(backup_path).name,
        )

    @app.get("/api/products/deleted")
    @app.get(f"{admin_path}/api/products/deleted")
    def get_deleted_products():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"products": store.get_deleted_products()})

    @app.get("/api/products/history")
    @app.get(f"{admin_path}/api/products/history")
    def get_product_history():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        history = store.get_product_history(
            limit=int(request.args.get("limit", "40")),
            actor=request.args.get("actor", ""),
            start_date=request.args.get("start_date"),
            end_date=request.args.get("end_date"),
        )
        return jsonify({"history": history})

    @app.get("/api/product-movements")
    @app.get(f"{admin_path}/api/product-movements")
    def get_product_movements():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.get_product_movements(
                product_id=int(request.args.get("product_id", "")),
                from_date=request.args.get("from_date"),
                to_date=request.args.get("to_date"),
                movement_type=request.args.get("movement_type", ""),
                keyword=request.args.get("keyword", ""),
            )
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.get("/api/receipts/history")
    @app.get(f"{admin_path}/api/receipts/history")
    def get_receipt_history():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        history = store.get_receipt_history(
            limit=int(request.args.get("limit", "40")),
            receipt_type=request.args.get("receipt_type", ""),
            start_date=request.args.get("start_date"),
            end_date=request.args.get("end_date"),
        )
        return jsonify({"history": history})

    @app.get("/api/transactions")
    @app.get(f"{admin_path}/api/transactions")
    def get_transactions():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify(
            {"transactions": store.get_transactions(limit=int(request.args.get("limit", "20")))}
        )

    @app.post("/api/transactions")
    @app.post(f"{admin_path}/api/transactions")
    def create_transaction():
        auth_error = require_inventory_adjust_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            transaction = store.create_transaction(
                product_id=int(payload.get("product_id", 0)),
                transaction_type=payload.get("transaction_type"),
                quantity=payload.get("quantity"),
                note=payload.get("note", ""),
                adjustment_reason=payload.get("adjustment_reason", ""),
                actor=str((session or {}).get("username") or ""),
                batch_code=payload.get("batch_code", ""),
                expiry_date=payload.get("expiry_date"),
            )
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã cập nhật tồn kho.",
            "transaction": transaction,
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/orders/checkout")
    @app.post(f"{admin_path}/api/orders/checkout")
    def checkout_order():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            order = store.create_checkout_order(
                customer_name=payload.get("customer_name"),
                items=payload.get("items", []),
                note=payload.get("note", ""),
                discount_amount=payload.get("discount_amount", 0),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã chốt giỏ hàng và xuất kho.",
            "order": order,
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/orders/quick-create")
    @app.post(f"{admin_path}/api/orders/quick-create")
    def quick_create_order():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            wants_zero = bool(payload.get("allow_zero_price") or payload.get("is_gift"))
            if wants_zero and not session and current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
                raise ValueError("Cần đăng nhập để xuất đơn giá 0đ (biếu/tặng).")
            result = store.create_quick_sale(
                target_cart_id=payload.get("target_cart_id", ""),
                customer_id=payload.get("customer_id", ""),
                customer_name=payload.get("customer_name", ""),
                document_date=payload.get("document_date", ""),
                note=payload.get("note", ""),
                items=payload.get("items", []),
                discount_amount=payload.get("discount_amount", 0),
                final_status=payload.get("final_status", "completed"),
                mark_paid=bool(payload.get("mark_paid")),
                payment_method=payload.get("payment_method", ""),
                payment_note=payload.get("payment_note", ""),
                actor_username=str((session or {}).get("username") or ""),
                allow_zero_price=wants_zero,
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "cart": result["cart"],
            "order": result["order"],
            "quick_summary": result["summary"],
            "carts": result["carts"],
            "customers": result["customers"],
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/orders/commit")
    @app.post(f"{admin_path}/api/orders/commit")
    def commit_order():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            result = store.commit_cart_order(
                payload.get("cart_id", ""),
                actor=str((session or {}).get("username") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã chốt đơn.",
            "cart": result["cart"],
            "order": {
                "order_code": result["order_code"],
                "committed_at": result["committed_at"],
            },
            "summary": store.get_summary(),
        })

    @app.post("/api/orders/ship")
    @app.post(f"{admin_path}/api/orders/ship")
    def ship_order():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.ship_cart_order(
                payload.get("cart_id", ""),
                actor=str((session or {}).get("username") or ""),
                shipped_at=payload.get("shipped_at", ""),
                ship_date=payload.get("ship_date", ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã xuất hàng.",
            "cart": result["cart"],
            "order": result["order"],
            "summary": store.get_summary(),
        })

    @app.post("/api/purchases/receive")
    @app.post(f"{admin_path}/api/purchases/receive")
    def receive_purchase():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.receive_purchase(
                payload.get("purchase_id", ""),
                discount_amount=payload.get("discount_amount"),
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
                received_at=payload.get("received_at", ""),
                received_date=payload.get("received_date", ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "receipt": result["receipt"],
            "purchase": result["purchase"],
            "purchases": result["purchases"],
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/purchases/quick-create")
    @app.post(f"{admin_path}/api/purchases/quick-create")
    def quick_create_purchase():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.create_quick_purchase(
                supplier_id=payload.get("supplier_id", ""),
                supplier_name=payload.get("supplier_name", ""),
                document_date=payload.get("document_date", ""),
                note=payload.get("note", ""),
                items=payload.get("items", []),
                discount_amount=payload.get("discount_amount", 0),
                final_status=payload.get("final_status", "received"),
                mark_paid=bool(payload.get("mark_paid")),
                payment_method=payload.get("payment_method", ""),
                payment_note=payload.get("payment_note", ""),
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
                target_purchase_id=payload.get("target_purchase_id", ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchase": result["purchase"],
            "receipt": result["receipt"],
            "quick_summary": result["summary"],
            "purchases": result["purchases"],
            "suppliers": result["suppliers"],
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/purchases/mark-paid")
    @app.post(f"{admin_path}/api/purchases/mark-paid")
    def mark_purchase_paid():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.mark_purchase_paid(
                payload.get("purchase_id", ""),
                discount_amount=payload.get("discount_amount"),
                paid_at=payload.get("paid_at"),
                payment_method=payload.get("payment_method", ""),
                payment_note=payload.get("payment_note", ""),
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchase": result["purchase"],
            "purchases": result["purchases"],
            "summary": store.get_summary(),
        })

    @app.post("/api/purchases/payment")
    @app.post(f"{admin_path}/api/purchases/payment")
    def update_purchase_payment():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.update_purchase_payment(
                payload.get("purchase_id", ""),
                discount_amount=payload.get("discount_amount"),
                paid_at=payload.get("paid_at"),
                paid_amount=payload.get("paid_amount"),
                payment_method=payload.get("payment_method", ""),
                payment_note=payload.get("payment_note", ""),
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchase": result["purchase"],
            "purchases": result["purchases"],
            "summary": store.get_summary(),
        })

    @app.post("/api/carts/item")
    @app.post(f"{admin_path}/api/carts/item")
    def update_cart_item():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.update_cart_item(
                payload.get("cart_id", ""),
                payload.get("item_id", ""),
                payload,
                actor=current_actor_name(),
            )
        except SyncConflictError as error:
            return jsonify({"error": str(error), "conflict": True}), 409
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.post("/api/carts/payment")
    @app.post(f"{admin_path}/api/carts/payment")
    def update_cart_payment():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.update_cart_payment(
                payload.get("cart_id", ""),
                payment_status=payload.get("payment_status", "paid"),
                paid_at=payload.get("paid_at"),
                paid_amount=payload.get("paid_amount"),
                payment_method=payload.get("payment_method", ""),
                payment_note=payload.get("payment_note", ""),
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "cart": result["cart"],
            "carts": result["carts"],
            "summary": store.get_summary(),
        })

    @app.put("/api/customers/<customer_id>")
    @app.put(f"{admin_path}/api/customers/<customer_id>")
    def update_customer_profile(customer_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.update_customer(
                customer_id,
                name=payload.get("name"),
                phone=payload.get("phone"),
                address=payload.get("address"),
                zalo_url=payload.get("zalo_url") if "zalo_url" in payload else payload.get("zaloUrl"),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.get("/api/reports/debts")
    @app.get(f"{admin_path}/api/reports/debts")
    def get_debt_summary_report():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify(store.get_debt_summary())

    @app.get("/api/expenses")
    @app.get(f"{admin_path}/api/expenses")
    def list_operating_expenses_route():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify({
            "expenses": store.list_operating_expenses(
                date_from=request.args.get("date_from", ""),
                date_to=request.args.get("date_to", ""),
            )
        })

    @app.post("/api/expenses")
    @app.post(f"{admin_path}/api/expenses")
    def create_operating_expense_route():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            expense = store.create_operating_expense(
                category=payload.get("category", "ship"),
                amount=payload.get("amount", 0),
                expense_date=payload.get("expense_date", ""),
                note=payload.get("note", ""),
                related_order_code=payload.get("related_order_code", ""),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({"message": "Đã ghi nhận chi phí.", "expense": expense}), 201

    @app.delete("/api/expenses/<expense_id>")
    @app.delete(f"{admin_path}/api/expenses/<expense_id>")
    def delete_operating_expense_route(expense_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.delete_operating_expense(expense_id, actor=current_actor_name())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(result)

    @app.get("/api/reports/net-profit")
    @app.get(f"{admin_path}/api/reports/net-profit")
    def get_net_profit_report():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        return jsonify(
            store.get_net_profit_summary(
                date_from=request.args.get("date_from", ""),
                date_to=request.args.get("date_to", ""),
            )
        )

    @app.get("/api/orders/<cart_id>/zalo-bill")
    @app.get(f"{admin_path}/api/orders/<cart_id>/zalo-bill")
    def get_order_zalo_bill(cart_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            return jsonify(store.format_zalo_bill(cart_id))
        except ValueError as error:
            return jsonify({"error": str(error)}), 404

    @app.get("/api/inventory/expiring-batches")
    @app.get(f"{admin_path}/api/inventory/expiring-batches")
    def get_expiring_batches_route():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            within_days = int(request.args.get("within_days", 7))
        except ValueError:
            return jsonify({"error": "Tham số within_days không hợp lệ."}), 400
        return jsonify(store.get_expiring_batches(within_days=within_days))

    @app.post("/api/inventory/stocktake")
    @app.post(f"{admin_path}/api/inventory/stocktake")
    def create_batch_stocktake_route():
        auth_error = require_inventory_adjust_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.create_batch_stocktake_receipt(
                items=payload.get("items", []),
                reason=payload.get("reason", "Kiểm kê kho theo đợt"),
                actor=current_actor_name(),
                document_date=payload.get("document_date", ""),
                note=payload.get("note", ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({**result, "summary": store.get_summary()}), 201

    @app.post("/api/purchases/received-item-expiry")
    @app.post(f"{admin_path}/api/purchases/received-item-expiry")
    def update_received_purchase_item_expiry():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            result = store.update_received_purchase_item_expiry(
                payload.get("purchase_id", ""),
                payload.get("purchase_item_id", ""),
                expiry_input_mode=payload.get("expiry_input_mode", "direct"),
                manufacture_date=payload.get("manufacture_date"),
                expiry_date=payload.get("expiry_date"),
                expected_updated_at=payload.get("expected_updated_at", ""),
                actor=str((session or {}).get("username") or ""),
            )
        except SyncConflictError as error:
            return jsonify({"error": str(error), "conflict": True}), 409
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã cập nhật hạn dùng của dòng nhập hàng.",
            "purchase": result["purchase"],
            "item": result["item"],
            "purchases": result["purchases"],
            "summary": store.get_summary(),
        })

    # Issue #182: Preserve legacy actor, permission, and receipt response contracts.
    @app.post("/api/purchases/repair")
    @app.post(f"{admin_path}/api/purchases/repair")
    def repair_purchase():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.repair_purchase_document(
                payload.get("purchase_id", ""),
                action=payload.get("action", ""),
                actor=str((session or {}).get("username") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": result["message"],
            "purchases": result["purchases"],
            "detached_receipt_codes": result["detached_receipt_codes"],
            "summary": store.get_summary(),
        })

    @app.post("/api/adjustments/inventory")
    @app.post(f"{admin_path}/api/adjustments/inventory")
    def create_inventory_adjustment():
        auth_error = require_inventory_adjust_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            receipt = store.create_inventory_adjustment_receipt(
                items=payload.get("items", []),
                reason=payload.get("reason", ""),
                note=payload.get("note", ""),
                actor=str((session or {}).get("username") or ""),
                document_date=payload.get("document_date", ""),
                adjustment_type=payload.get("adjustment_type", "inventory_adjustment"),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã tạo phiếu điều chỉnh tồn.",
            "receipt": receipt,
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/returns/customers")
    @app.post(f"{admin_path}/api/returns/customers")
    def create_customer_return():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            receipt = store.create_customer_return_receipt(
                customer_name=payload.get("customer_name", ""),
                items=payload.get("items", []),
                note=payload.get("note", ""),
                source_type=payload.get("source_type", ""),
                source_code=payload.get("source_code", ""),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã tạo phiếu trả hàng khách.",
            "receipt": receipt,
            "summary": store.get_summary(),
        }), 201

    @app.post("/api/returns/suppliers")
    @app.post(f"{admin_path}/api/returns/suppliers")
    def create_supplier_return():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        store = current_app.extensions["qltpchay.store"]
        try:
            receipt = store.create_supplier_return_receipt(
                supplier_name=payload.get("supplier_name", ""),
                items=payload.get("items", []),
                note=payload.get("note", ""),
                source_type=payload.get("source_type", ""),
                source_code=payload.get("source_code", ""),
                actor=current_actor_name(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã tạo phiếu trả nhà cung cấp.",
            "receipt": receipt,
            "summary": store.get_summary(),
        }), 201

    def submit_document_cancel_request(document_type: str, document_id: str):
        config = current_app.config["SYSTEM_CONFIG"]
        if not config.get("EnableLogin"):
            return jsonify({
                "error": "Cần bật EnableLogin để dùng luồng hủy có phê duyệt."
            }), 400
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            request_doc = store.create_document_cancel_request(
                document_type=document_type,
                document_id=document_id,
                reason=payload.get("reason", ""),
                actor=str((session or {}).get("username") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        document_label = "đơn xuất" if document_type == "order" else "phiếu nhập"
        subject = (
            f"Yêu cầu hủy {document_label} "
            f"{request_doc.get('document_code') or request_doc.get('document_id') or ''}"
        ).strip()
        body = "\n".join([
            "Có yêu cầu hủy chứng từ mới cần phê duyệt.",
            f"Request: {request_doc.get('request_code') or request_doc.get('request_id') or ''}",
            f"Loại chứng từ: {document_label}",
            f"Mã chứng từ: {request_doc.get('document_code') or request_doc.get('document_id') or ''}",
            f"Người yêu cầu: {request_doc.get('requested_by') or ''}",
            f"Lý do: {request_doc.get('cancel_reason') or ''}",
            f"Thời gian: {request_doc.get('created_at') or ''}",
            "Mở màn Xuất hàng hoặc Nhập hàng trong app để duyệt/từ chối yêu cầu.",
        ])
        try:
            mail_result = send_mail_notification(
                mail_config=config.get("mail", {}),
                subject=subject,
                body=body,
            )
        except Exception as error:
            mail_result = {"sent": False, "skipped": False, "reason": str(error)}
        message = (
            "Đã gửi yêu cầu hủy đơn chờ phê duyệt."
            if document_type == "order"
            else "Đã gửi yêu cầu hủy phiếu nhập chờ phê duyệt."
        )
        response_payload = {
            "message": message,
            "request": request_doc,
            "mail_notification": mail_result,
            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
        }
        if mail_result.get("sent"):
            response_payload["notification_message"] = "Đã gửi mail thông báo phê duyệt."
        elif not mail_result.get("skipped"):
            response_payload["notification_warning"] = (
                "Không gửi được mail thông báo, nhưng yêu cầu hủy đã được lưu."
            )
        return jsonify(response_payload), 201

    @app.post("/api/orders/<document_id>/cancel-request")
    @app.post(f"{admin_path}/api/orders/<document_id>/cancel-request")
    def create_order_cancel_request(document_id: str):
        return submit_document_cancel_request("order", document_id)

    @app.post("/api/purchases/<document_id>/cancel-request")
    @app.post(f"{admin_path}/api/purchases/<document_id>/cancel-request")
    def create_purchase_cancel_request(document_id: str):
        return submit_document_cancel_request("purchase", document_id)

    @app.post("/api/document-cancel-requests/<request_id>/approve")
    @app.post(f"{admin_path}/api/document-cancel-requests/<request_id>/approve")
    def approve_document_cancel_request(request_id: str):
        auth_error = require_document_cancel_approval()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            result = store.approve_document_cancel_request(
                request_id,
                actor=str((session or {}).get("username") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã duyệt và hủy chứng từ.",
            **result,
            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
            "summary": store.get_summary(),
            **store.get_sync_state(),
        })

    @app.post("/api/document-cancel-requests/<request_id>/reject")
    @app.post(f"{admin_path}/api/document-cancel-requests/<request_id>/reject")
    def reject_document_cancel_request(request_id: str):
        auth_error = require_document_cancel_approval()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            request_doc = store.reject_document_cancel_request(
                request_id,
                actor=str((session or {}).get("username") or ""),
                reason=payload.get("reason", ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã từ chối yêu cầu hủy chứng từ.",
            "request": request_doc,
            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
        })

    @app.post("/api/orders/bulk-create")
    @app.post(f"{admin_path}/api/orders/bulk-create")
    def bulk_create_orders():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        config = current_app.config["SYSTEM_CONFIG"]
        login_enabled = bool(config.get("EnableLogin"))
        if login_enabled:
            auth_error = require_authenticated_session()
            if auth_error is not None:
                return auth_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        role = str((session or {}).get("role") or "")
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }

        def has_permission(permission: str) -> bool:
            return role == "admin" or permission in permissions

        mode = str(payload.get("mode") or "").strip()
        if mode == "commit_valid" and not has_permission("bulk_order_commit"):
            return jsonify({"error": "Tài khoản này không có quyền chốt nhiều đơn."}), 401
        if (
            login_enabled
            and mode != "commit_valid"
            and not has_permission("bulk_order_create")
            and not has_permission("bulk_order_commit")
        ):
            return jsonify({"error": "Tài khoản này không có quyền tạo nhiều đơn."}), 401

        can_manage_requests = has_permission("order_batch_manage")
        approval_required = login_enabled and not can_manage_requests
        request_id = payload.get("request_id") or payload.get("requestId") or ""
        orders = payload.get("orders") or []
        allow_duplicates = bool(payload.get("allow_duplicates") or payload.get("allowDuplicates"))
        actor = str((session or {}).get("username") or "")
        store = current_app.extensions["qltpchay.store"]
        try:
            if approval_required:
                result = store.create_bulk_order_request(
                    mode=mode,
                    request_id=request_id,
                    orders=orders,
                    actor=actor,
                )
                message = (
                    "Đã gửi yêu cầu chốt nhiều đơn để chờ duyệt."
                    if mode == "commit_valid"
                    else "Đã gửi yêu cầu lưu nhiều đơn nháp để chờ duyệt."
                )
            else:
                result = store.bulk_create_orders(
                    mode=mode,
                    request_id=request_id,
                    orders=orders,
                    actor=actor,
                    allow_duplicates=allow_duplicates,
                )
                message = "Đã chốt các đơn hợp lệ." if mode == "commit_valid" else "Đã lưu các đơn nháp."
        except BulkOrderRequestDuplicateError as error:
            return jsonify({
                "error": str(error),
                "code": "bulk_order_duplicate_request",
                "duplicates": error.duplicates,
                "approval_required": approval_required,
                "can_continue": can_manage_requests,
            }), 409
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": message,
            **result,
            "inventory_summary": store.get_summary(),
        })

    @app.post("/api/orders/bulk-requests/<request_id>/approve")
    @app.post(f"{admin_path}/api/orders/bulk-requests/<request_id>/approve")
    def approve_bulk_order_request(request_id: str):
        auth_error = require_named_permission(
            "order_batch_manage",
            "Tài khoản này không có quyền duyệt yêu cầu xuất nhanh.",
        )
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            request_doc = store.approve_bulk_order_request(
                request_id,
                actor=str((session or {}).get("username") or ""),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã approve yêu cầu xuất nhanh.",
            "request": request_doc,
            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
        })

    @app.post("/api/orders/bulk-requests/<request_id>/reject")
    @app.post(f"{admin_path}/api/orders/bulk-requests/<request_id>/reject")
    def reject_bulk_order_request(request_id: str):
        auth_error = require_named_permission(
            "order_batch_manage",
            "Tài khoản này không có quyền từ chối yêu cầu xuất nhanh.",
        )
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            request_doc = store.reject_bulk_order_request(
                request_id,
                actor=str((session or {}).get("username") or ""),
                reason=payload.get("reason") or "",
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã reject yêu cầu xuất nhanh.",
            "request": request_doc,
            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
        })

    @app.post("/api/orders/bulk-requests/<request_id>/delete")
    @app.post(f"{admin_path}/api/orders/bulk-requests/<request_id>/delete")
    def delete_bulk_order_request(request_id: str):
        if current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            auth_error = require_authenticated_session()
            if auth_error is not None:
                return auth_error
        store = current_app.extensions["qltpchay.store"]
        request_doc = store.get_bulk_order_request(request_id)
        if not request_doc:
            return jsonify({"error": "Không tìm thấy yêu cầu xuất nhanh."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        username = str((session or {}).get("username") or "")
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }
        can_manage = str((session or {}).get("role") or "") == "admin" or "order_batch_manage" in permissions
        if not (can_manage or username == str(request_doc.get("requested_by") or "").strip()):
            return jsonify({
                "error": "Chỉ owner hoặc user quản lý mới được xóa yêu cầu xuất nhanh này."
            }), 401
        try:
            deleted_request = store.delete_bulk_order_request(
                request_id,
                actor=username,
                can_manage=can_manage,
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã xóa yêu cầu xuất nhanh chờ duyệt.",
            "request": deleted_request,
            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
        })

    @app.post("/api/orders/bulk-requests/<request_id>/process")
    @app.post(f"{admin_path}/api/orders/bulk-requests/<request_id>/process")
    def process_bulk_order_request(request_id: str):
        if current_app.config["SYSTEM_CONFIG"].get("EnableLogin"):
            auth_error = require_authenticated_session()
            if auth_error is not None:
                return auth_error
        store = current_app.extensions["qltpchay.store"]
        request_doc = store.get_bulk_order_request(request_id)
        if not request_doc:
            return jsonify({"error": "Không tìm thấy yêu cầu xuất nhanh."}), 400
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        username = str((session or {}).get("username") or "")
        permissions = {
            str(permission or "").strip()
            for permission in ((session or {}).get("permissions") or [])
            if str(permission or "").strip()
        }
        can_manage = str((session or {}).get("role") or "") == "admin" or "order_batch_manage" in permissions
        if not (can_manage or username == str(request_doc.get("requested_by") or "").strip()):
            return jsonify({
                "error": "Tài khoản này không có quyền xử lý yêu cầu xuất nhanh đã duyệt."
            }), 401
        try:
            result = store.process_bulk_order_request(request_id, actor=username)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã xử lý yêu cầu xuất nhanh đã duyệt.",
            **result,
            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
            "inventory_summary": store.get_summary(),
        })

    @app.get("/api/orders/bulk-requests/<request_id>/history")
    @app.get(f"{admin_path}/api/orders/bulk-requests/<request_id>/history")
    def get_bulk_order_request_history(request_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        limit = int(request.args.get("limit", "30"))
        request_doc = store.get_bulk_order_request(request_id)
        if not request_doc:
            return jsonify({"error": "Không tìm thấy yêu cầu xuất nhanh."}), 400
        return jsonify({
            "request": request_doc,
            "history": store.get_bulk_order_request_change_history(request_id, limit=limit),
        })

    @app.get("/api/document-cancel-requests/<request_id>/history")
    @app.get(f"{admin_path}/api/document-cancel-requests/<request_id>/history")
    def get_document_cancel_request_history(request_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        limit = int(request.args.get("limit", "30"))
        request_doc = store.get_document_cancel_request(request_id)
        if not request_doc:
            return jsonify({"error": "Không tìm thấy yêu cầu hủy."}), 400
        return jsonify({
            "request": request_doc,
            "history": store.get_document_cancel_request_change_history(request_id, limit=limit),
        })

    @app.get("/api/orders/<cart_id>/history")
    @app.get(f"{admin_path}/api/orders/<cart_id>/history")
    def get_order_history(cart_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        limit = int(request.args.get("limit", "30"))
        carts = store.get_sync_state().get("carts", [])
        cart = next(
            (entry for entry in carts if str(entry.get("id") or "").strip() == cart_id.strip()),
            None,
        )
        if not cart:
            return jsonify({"error": "Không tìm thấy đơn hàng."}), 400
        return jsonify({
            "cart": cart,
            "history": store.get_cart_change_history(cart_id, limit=limit),
        })

    @app.get("/api/purchases/<purchase_id>/history")
    @app.get(f"{admin_path}/api/purchases/<purchase_id>/history")
    def get_purchase_history(purchase_id: str):
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        limit = int(request.args.get("limit", "30"))
        purchases = store.get_sync_state().get("purchases", [])
        purchase = next(
            (entry for entry in purchases if str(entry.get("id") or "").strip() == purchase_id.strip()),
            None,
        )
        if not purchase:
            return jsonify({"error": "Không tìm thấy phiếu nhập."}), 400
        return jsonify({
            "purchase": purchase,
            "history": store.get_purchase_change_history(purchase_id, limit=limit),
        })

    @app.get("/api/runtime-version")
    @app.get(f"{admin_path}/api/runtime-version")
    def get_runtime_version():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        metadata = session_status_payload(session_token="")
        return jsonify({
            **store.get_runtime_version(),
            "app": metadata["app"],
            "debug": metadata["debug"],
            "pagination": metadata["pagination"],
        })

    @app.get("/api/reports/monthly")
    @app.get(f"{admin_path}/api/reports/monthly")
    def get_monthly_report():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        try:
            payload = store.get_monthly_report(
                months=int(request.args.get("months", "6")),
                focus_month=request.args.get("focus_month"),
                start_date=request.args.get("start_date"),
                end_date=request.args.get("end_date"),
            )
        except ValueError:
            return jsonify({"error": "Bộ lọc báo cáo không hợp lệ."}), 400
        return jsonify(payload)

    @app.get("/api/procurement/status")
    @app.get(f"{admin_path}/api/procurement/status")
    def get_procurement_status():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        return jsonify(procurement_status_payload())

    @app.get("/api/procurement/planner")
    @app.get(f"{admin_path}/api/procurement/planner")
    def get_procurement_planner():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        config = current_app.config["SYSTEM_CONFIG"]
        procurement = config.get("procurement", {})
        if (
            procurement.get("required_login_for_batch_mode", True)
            and not config.get("EnableLogin")
        ):
            return jsonify(
                {"error": "Batch mode cần bật EnableLogin để xác định người giữ khóa."}
            ), 400
        permissions = procurement_permission_payload(include_lock_owner=False)
        if not permissions["can_manage_batch"]:
            return jsonify({"error": "Tài khoản này không có quyền xử lý kỳ gom nhập."}), 401
        store = current_app.extensions["qltpchay.store"]
        try:
            planner = store.get_procurement_planner(
                scope_type=request.args.get("scope", "all"),
                scope_code=request.args.get(
                    "scope_code",
                    request.args.get("cart_id", request.args.get("product_id", "")),
                ),
                lock_timeout_minutes=procurement_lock_timeout(),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            **planner,
            "config": procurement_public_config(),
            "permissions": procurement_permission_payload(),
        })

    # Issue #182: Match legacy procurement manager gates and preserve batch response contracts.
    @app.post("/api/procurement/batch/start")
    @app.post(f"{admin_path}/api/procurement/batch/start")
    def start_procurement_batch():
        auth_error = require_procurement_manager()
        if auth_error is not None:
            return auth_error
        _payload, payload_error = procurement_json_payload()
        if payload_error is not None:
            return payload_error
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            result = store.start_procurement_batch(
                username=str((session or {}).get("username") or ""),
                role=str((session or {}).get("role") or ""),
                lock_timeout_minutes=procurement_lock_timeout(),
            )
        except ProcurementBatchStartConflictError as error:
            return jsonify({
                "error": str(error),
                "code": "procurement_batch_start_conflicts",
                "conflicts": error.conflicts,
            }), 400
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã bắt đầu kỳ gom nhập.",
            **{
                **result,
                "config": procurement_public_config(),
                "permissions": procurement_permission_payload(result),
            },
        })

    @app.post("/api/procurement/batch/finish")
    @app.post(f"{admin_path}/api/procurement/batch/finish")
    def finish_procurement_batch():
        auth_error = require_procurement_manager()
        if auth_error is not None:
            return auth_error
        _payload, payload_error = procurement_json_payload()
        if payload_error is not None:
            return payload_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.finish_procurement_batch(
                username=str((session or {}).get("username") or ""),
                role=str((session or {}).get("role") or ""),
            )
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã kết thúc kỳ gom nhập.",
            **result,
            "config": procurement_public_config(),
            "permissions": procurement_permission_payload(result),
        })

    @app.post("/api/procurement/batch/refresh-lock")
    @app.post(f"{admin_path}/api/procurement/batch/refresh-lock")
    def refresh_procurement_batch_lock():
        auth_error = require_procurement_manager()
        if auth_error is not None:
            return auth_error
        _payload, payload_error = procurement_json_payload()
        if payload_error is not None:
            return payload_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.refresh_procurement_batch_lock(
                username=str((session or {}).get("username") or ""),
                role=str((session or {}).get("role") or ""),
                lock_timeout_minutes=procurement_lock_timeout(),
            )
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({
            "message": "Đã gia hạn khóa kỳ gom nhập.",
            **result,
            "config": procurement_public_config(),
            "permissions": procurement_permission_payload(result),
        })

    @app.post("/api/procurement/purchases/create-draft")
    @app.post(f"{admin_path}/api/procurement/purchases/create-draft")
    def create_procurement_purchase_draft():
        auth_error = require_procurement_manager()
        if auth_error is not None:
            return auth_error
        payload, payload_error = procurement_json_payload()
        if payload_error is not None:
            return payload_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.create_procurement_purchase_for_product(
                product_id=int(payload.get("product_id", 0)),
                quantity=payload.get("quantity", 0),
                supplier_name=payload.get("supplier_name", ""),
                actor=str((session or {}).get("username") or ""),
                role=str((session or {}).get("role") or ""),
                scope_type=payload.get("scope_type", "all"),
                scope_code=payload.get("scope_code", ""),
            )
            return jsonify({
                "message": "Đã tạo phiếu nhập từ kỳ gom nhập.",
                "purchase": result["purchase"],
                "purchases": result["purchases"],
                "planner": result["planner"],
                "summary": store.get_summary(),
            }), 201
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

    @app.post("/api/procurement/purchases/create-drafts")
    @app.post(f"{admin_path}/api/procurement/purchases/create-drafts")
    def create_procurement_purchase_drafts():
        auth_error = require_procurement_manager()
        if auth_error is not None:
            return auth_error
        payload, payload_error = procurement_json_payload()
        if payload_error is not None:
            return payload_error
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.create_procurement_purchases(
                lines=payload.get("lines", []),
                actor=str((session or {}).get("username") or ""),
                role=str((session or {}).get("role") or ""),
                scope_type=payload.get("scope_type", "all"),
                scope_code=payload.get("scope_code", ""),
            )
            created_count = len(result.get("created_purchases") or [])
            return jsonify({
                "message": f"Đã tạo/cập nhật {created_count} phiếu nhập từ kỳ gom nhập.",
                "created_purchases": result["created_purchases"],
                "created_purchase_ids": result["created_purchase_ids"],
                "skipped": result["skipped"],
                "purchases": result["purchases"],
                "planner": result["planner"],
                "summary": store.get_summary(),
            }), 201
        except (TypeError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

    @app.get("/api/state")
    @app.get(f"{admin_path}/api/state")
    def get_application_state():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        store = current_app.extensions["qltpchay.store"]
        metadata = session_status_payload(session_token="")
        sync_state = store.get_sync_state()
        return jsonify({
            "app": metadata["app"],
            "debug": metadata["debug"],
            "pagination": metadata["pagination"],
            "products": store.get_products(),
            "summary": store.get_summary(),
            "transactions": store.get_transactions(
                limit=int(request.args.get("transaction_limit", "16")),
            ),
            "runtime_version": store.get_runtime_version(),
            "procurement": procurement_status_payload(),
            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
            **sync_state,
        })

    @app.put("/api/state")
    @app.put(f"{admin_path}/api/state")
    def save_application_state():
        auth_error = require_authenticated_session()
        if auth_error is not None:
            return auth_error
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Dữ liệu JSON không hợp lệ."}), 400
        payload["actor"] = payload.get("actor") or current_actor_name()
        store = current_app.extensions["qltpchay.store"]
        session, _expired = current_app.extensions["qltpchay.admin_sessions"].resolve_session(
            get_session_token(),
            touch=False,
        )
        try:
            sync_state = store.save_sync_state(
                payload,
                actor_username=str((session or {}).get("username") or ""),
                actor_role=str((session or {}).get("role") or ""),
            )
        except SyncConflictError as error:
            return jsonify({
                "error": str(error),
                "conflict": {
                    "state_key": error.state_key,
                    "expected_updated_at": error.expected_updated_at,
                    "actual_updated_at": error.actual_updated_at,
                },
            }), 409
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        metadata = session_status_payload(session_token="")
        return jsonify({
            "message": "Đã lưu dữ liệu đồng bộ.",
            "app": metadata["app"],
            "debug": metadata["debug"],
            "pagination": metadata["pagination"],
            "runtime_version": store.get_runtime_version(),
            **sync_state,
        })

    @app.get("/api/public/orders")
    @app.get(f"{admin_path}/api/public/orders")
    def public_orders():
        phone = str(request.args.get("phone") or "").strip()
        zalo_id = str(request.args.get("zalo_id") or "").strip()
        if not phone and not zalo_id:
            return jsonify({"error": "Cần số điện thoại hoặc Zalo ID để tra cứu."}), 400
        store = current_app.extensions["qltpchay.store"]
        return jsonify({"orders": store.get_public_orders(phone=phone, zalo_id=zalo_id)})

    @app.post("/api/public/orders")
    @app.post(f"{admin_path}/api/public/orders")
    def submit_public_order():
        # #Issue182: Keep online-order creation on InventoryStore and use the app's injected config.
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            payload = {}
        config = current_app.config["SYSTEM_CONFIG"]
        zalo_config = config.get("zalo_login", {})
        if zalo_config.get("require_zalo_login", True) and not payload.get("zalo_id"):
            return jsonify(
                {"error": "Hệ thống yêu cầu đăng nhập bằng Zalo để xác thực đặt hàng."}
            ), 400

        store = current_app.extensions["qltpchay.store"]
        try:
            result = store.create_online_order(
                customer_name=payload.get("customer_name") or "",
                customer_phone=payload.get("customer_phone") or "",
                customer_address=payload.get("customer_address") or "",
                zalo_id=payload.get("zalo_id") or "",
                avatar_url=payload.get("avatar_url") or "",
                note=payload.get("note") or "",
                items=payload.get("items") or [],
                force_new_order=bool(payload.get("force_new_order", False)),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except Exception:
            log_error("Flask public order creation failed.", exc_info=True)
            return jsonify({"error": "Lỗi hệ thống nội bộ."}), 500
        return jsonify(result), 201

    return app

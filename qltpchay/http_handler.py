import base64
import csv
import gzip
import hashlib
import html
import io
import json
import mimetypes
import re
import sys
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, parse_qsl, urlparse
from qltpchay.logger import log_error, log_info
from qltpchay.lunar_calendar import PREORDER_REMINDER_WINDOW_DAYS, next_preorder_lunar_date, solar_to_vietnamese_lunar

from .ai_assistant import user_can_use_ai_assistant
from .auth import build_port_scoped_cookie_name, build_session_cookie_name_candidates, parse_cookie_header
from . import constants as constants
from . import helpers
from .constants import ADMIN_SESSION_COOKIE, APP_NAME, DATA_DIR, JS_ASSET_VERSIONS_PATH, STATIC_DIR
from .config import DEFAULT_APP_VERSION, _normalize_mail_config, save_system_config as persist_system_config
from .js_asset_versions import JavaScriptAssetVersionManager
from .mailer import send_mail_notification
from .store import BulkOrderRequestDuplicateError, ProcurementBatchStartConflictError, SyncConflictError


def _public_mail_config(mail_config: dict | None) -> dict:
    config = mail_config if isinstance(mail_config, dict) else {}
    return {
        "enabled": bool(config.get("enabled")),
        "smtp_host": str(config.get("smtp_host") or ""),
        "smtp_port": int(config.get("smtp_port") or 587),
        "username": str(config.get("username") or ""),
        "has_password": bool(config.get("password")),
        "from_email": str(config.get("from_email") or ""),
        "to_emails": [str(email or "").strip() for email in (config.get("to_emails") or []) if str(email or "").strip()],
        "use_tls": bool(config.get("use_tls")),
        "use_ssl": bool(config.get("use_ssl")),
        "subject_prefix": str(config.get("subject_prefix") or ""),
    }


def create_handler(store, admin_sessions, system_config: dict | None = None):
    enable_conflict = bool((system_config or {}).get("EnableMultiuserConflictCheck", True))
    store.enable_multiuser_conflict_check = enable_conflict
    debug_config = (system_config or {}).get("debug", {})
    pagination_config = (system_config or {}).get("pagination", {})
    procurement_config = (system_config or {}).get("procurement", {})
    mail_config = (system_config or {}).get("mail", {})
    auth_enabled = bool((system_config or {}).get("EnableLogin"))
    app_version = str((system_config or {}).get("version") or "").strip() or DEFAULT_APP_VERSION
    asset_versions_path = Path((system_config or {}).get("asset_versions_path") or JS_ASSET_VERSIONS_PATH)
    js_asset_versions = JavaScriptAssetVersionManager(
        static_root=STATIC_DIR,
        manifest_path=asset_versions_path,
        app_version=app_version,
    )
    js_asset_versions.refresh_all()
    long_lived_asset_cache = "public, max-age=31536000, immutable"
    short_lived_asset_cache = "public, max-age=3600"
    revalidated_cache = "no-cache, must-revalidate"
    try:
        session_timeout_minutes = max(1, int((system_config or {}).get("session_timeout_minutes", 360)))
    except (TypeError, ValueError):
        session_timeout_minutes = 360
    try:
        admin_session_timeout_minutes = max(1, int((system_config or {}).get("admin_session_timeout_minutes", 30)))
    except (TypeError, ValueError):
        admin_session_timeout_minutes = 30

    class InventoryRequestHandler(BaseHTTPRequestHandler):
        @staticmethod
        def _get_app_info() -> dict:
            return {
                "name": APP_NAME,
                "version": app_version,
            }

        @staticmethod
        def _get_pagination_info() -> dict:
            try:
                items_per_page = max(1, int(pagination_config.get("items_per_page", 10)))
            except (TypeError, ValueError):
                items_per_page = 10
            try:
                documents_per_page = max(1, int(pagination_config.get("documents_per_page", 10)))
            except (TypeError, ValueError):
                documents_per_page = 10
            return {
                "items_per_page": items_per_page,
                "documents_per_page": documents_per_page,
            }

        @staticmethod
        def _get_procurement_public_config() -> dict:
            return {
                "batch_planner_enabled": bool(procurement_config.get("batch_planner_enabled", True)),
                "allow_daily_quick_shortage_flow": bool(
                    procurement_config.get("allow_daily_quick_shortage_flow", True)
                ),
                "required_login_for_batch_mode": bool(
                    procurement_config.get("required_login_for_batch_mode", True)
                ),
            }

        @staticmethod
        def _get_procurement_lock_timeout_minutes() -> int:
            try:
                return max(1, int(procurement_config.get("batch_lock_timeout_minutes", 180)))
            except (TypeError, ValueError):
                return 180

        @staticmethod
        def _procurement_requires_login() -> bool:
            return bool(procurement_config.get("required_login_for_batch_mode", True))

        @staticmethod
        def _get_debug_info() -> dict:
            return {
                "sync_state": bool(debug_config.get("sync_state")),
            }

        @classmethod
        def _is_sync_debug_enabled(cls) -> bool:
            return cls._get_debug_info()["sync_state"]

        def _build_sync_debug_summary(self, payload: dict | None) -> dict:
            payload = payload or {}
            keys = [
                key
                for key in ("customers", "suppliers", "carts", "purchases")
                if isinstance(payload.get(key), list)
            ]
            purchase_statuses: dict[str, int] = {}
            for purchase in payload.get("purchases", []) if isinstance(payload.get("purchases"), list) else []:
                status = str(purchase.get("status") or "draft")
                purchase_statuses[status] = purchase_statuses.get(status, 0) + 1

            return {
                "client": f"{self.client_address[0]}:{self.client_address[1]}",
                "actor": str(payload.get("actor") or ""),
                "keys": keys,
                "counts": {
                    key: len(payload.get(key) or [])
                    for key in keys
                },
                "purchase_statuses": purchase_statuses,
                "expected_updated_at": payload.get("expected_updated_at", {}),
            }

        def _log_sync_debug(self, message: str, payload: dict | None = None) -> None:
            if not self._is_sync_debug_enabled():
                return
            timestamp = datetime.now().isoformat(timespec="seconds")
            summary = self._build_sync_debug_summary(payload)
            line = f"[sync-debug] {timestamp} {message}: {json.dumps(summary, ensure_ascii=False)}"
            try:
                sys.stdout.buffer.write(line.encode(sys.stdout.encoding or "utf-8", errors="backslashreplace") + b"\n")
                sys.stdout.flush()
            except Exception:
                pass

        @staticmethod
        def _normalize_route_path(raw_path: str) -> str:
            parsed_path = urlparse(raw_path).path or "/"
            if parsed_path == "/":
                return "/"
            if parsed_path.endswith("/favicon.ico"):
                return "/favicon.ico"
                
            lower_path = parsed_path.lower()
            for marker in ("/static/", "/api/", "/images/"):
                marker_index = lower_path.find(marker)
                if marker_index >= 0:
                    return parsed_path[marker_index:]
                    
            if "/productlist" in lower_path:
                return "/ProductList"
                
            admin_path = str((system_config or {}).get("admin_path", "/admin")).lower()
            if not admin_path.startswith("/"):
                admin_path = "/" + admin_path

            if lower_path.endswith(admin_path) or lower_path.endswith(admin_path + "/"):
                return admin_path
                
            last_segment = parsed_path.rsplit("/", 1)[-1]
            if not last_segment or "." not in last_segment:
                return "/"
            return parsed_path

        def do_GET(self) -> None:
            log_info(f"GET {self.path}")
            try:
                self._do_GET_internal()
            except Exception as e:
                log_error(f"Error in do_GET for {self.path}: {e}", exc_info=True)
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Lỗi hệ thống nội bộ."})

        def _do_GET_internal(self) -> None:
            parsed = urlparse(self.path)
            route = self._normalize_route_path(parsed.path)

            if route == "/":
                self._serve_static_file("public_products.html", request_path=parsed.path)
                return

            admin_path = str((system_config or {}).get("admin_path", "/admin")).lower()
            if not admin_path.startswith("/"):
                admin_path = "/" + admin_path

            if route.lower() == admin_path:
                self._serve_static_file("index.html", request_path=parsed.path)
                return

            if route.lower() == "/productlist":
                self._serve_static_file("public_products.html", request_path=parsed.path)
                return

            if route == "/favicon.ico":
                self.send_response(HTTPStatus.NO_CONTENT)
                self.end_headers()
                return

            if route.startswith("/static/"):
                self._serve_static_file(route.removeprefix("/static/"))
                return

            if route.startswith("/images/"):
                self._serve_static_file(route.removeprefix("/images/"), base_dir=constants.DATA_DIR / "images")
                return

            if route == "/api/session/status":
                self._send_json(HTTPStatus.OK, self._get_session_status_payload())
                return


            if route == "/api/admin/zalo-groups":
                self._send_json(HTTPStatus.OK, {"zalo_groups": store.get_zalo_groups()})
                return
            if route == "/api/admin/status":
                self._send_json(HTTPStatus.OK, self._get_session_status_payload())
                return

            if route == "/api/public/products":
                # Issue 179: Tính ngày âm lịch theo múi giờ Việt Nam để nhắc khách đặt trước.
                vietnam_now = datetime.now(timezone(timedelta(hours=7)))
                lunar_day, lunar_month, lunar_year, is_leap_month = solar_to_vietnamese_lunar(vietnam_now.date())
                days_until_reminder, reminder_day, reminder_month, reminder_year, reminder_is_leap_month = next_preorder_lunar_date(vietnam_now.date())
                all_products = store.get_products()
                sales_stats = store.get_product_sales_stats()
                public_products = [
                    {
                        "id": p["id"],
                        "name": p["name"],
                        "category": p["category"],
                        "unit": p["unit"],
                        # #Issue180: Public catalog displays and orders using the configured sale unit.
                        "default_sale_unit": p.get("default_sale_unit") or p["unit"],
                        "sale_price": p["sale_price"],
                        "current_stock": p.get("current_stock", 0),
                        # Public stock badges must use the same threshold rule as internal product screens.
                        "is_low_stock": bool(p.get("is_low_stock", False)),
                        "incoming_open_purchases": p.get("incoming_open_purchases", 0),
                        "sold_count": sales_stats.get(p["id"], 0),
                        "images": p["images"],
                        "details": p["details"],
                        "recipe": p.get("recipe", ""),
                        "note": p.get("note", ""),
                        # Issue 169: Cung cấp đơn vị quy đổi và đơn vị nhỏ nhất để so sánh hết hàng
                        "unit_conversions": p.get("unit_conversions", []),
                        "min_unit": helpers.get_product_min_unit(p),
                    }
                    for p in all_products
                    if p.get("is_public", 1) and not p.get("is_deleted", 0)
                ]
                from qltpchay.config import load_system_config
                current_sys_config = load_system_config()
                public_web_config = current_sys_config.get("public_web", {})
                zalo_config = current_sys_config.get("zalo_login", {})

                self._send_json(HTTPStatus.OK, {
                    "products": public_products,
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
                        **public_web_config,
                        "require_zalo_login": bool(zalo_config.get("require_zalo_login", True)),
                        "seller_zalo_url": str(zalo_config.get("seller_zalo_url", "")).strip(),
                        "order_note_shipping": str(zalo_config.get("order_note_shipping", "Chưa bao gồm chi phí vận chuyển")).strip(),
                        "zalo_confirm_template": str(zalo_config.get("zalo_confirm_template", "")).strip(),
                    }
                })
                return

            if route == "/api/public/orders":
                query = parse_qs(parsed.query)
                phone = str(query.get("phone", [""])[0]).strip()
                zalo_id = str(query.get("zalo_id", [""])[0]).strip()
                if not phone and not zalo_id:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Cần số điện thoại hoặc Zalo ID để tra cứu."})
                    return
                orders = store.get_public_orders(phone=phone, zalo_id=zalo_id)
                self._send_json(HTTPStatus.OK, {"orders": orders})
                return

            if route == "/api/public/zalo-login":
                from qltpchay.config import load_system_config
                current_sys_config = load_system_config()
                zalo_config = current_sys_config.get("zalo_login", {})
                app_id = zalo_config.get("app_id")
                mock_mode = zalo_config.get("mock_test_mode")
                if mock_mode:
                    mock_url = f"./zalo-callback?code=MOCK_CODE"
                    self.send_response(HTTPStatus.FOUND)
                    self.send_header("Location", mock_url)
                    self.end_headers()
                    return
                
                if not app_id:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Chưa cấu hình Zalo App ID."})
                    return
                
                # Allow manual override via config
                redirect_uri = zalo_config.get("callback_url")
                if not redirect_uri:
                    # Try to reconstruct from headers (supporting reverse proxies)
                    fwd_proto = self.headers.get("X-Forwarded-Proto")
                    fwd_host = self.headers.get("X-Forwarded-Host")
                    
                    host = fwd_host or self.headers.get("Host") or "localhost"
                    if fwd_proto:
                        protocol = fwd_proto
                    else:
                        protocol = "https" if "localhost" not in host and "127.0.0.1" not in host else "http"
                        
                    raw_path = urlparse(self.path).path
                    
                    # Extract any subpath prefix before /api/ in raw_path
                    raw_prefix = ""
                    if "/api/" in raw_path:
                        raw_prefix = raw_path.split("/api/")[0]
                    
                    fwd_prefix = self.headers.get("X-Forwarded-Prefix") or ""
                    if not fwd_prefix and not raw_prefix:
                        referer = self.headers.get("Referer")
                        if referer:
                            ref_path = urlparse(referer).path
                            if ref_path.endswith("/index.html"):
                                ref_path = ref_path[:-11]
                            if ref_path.endswith("/"):
                                ref_path = ref_path[:-1]
                            if "/api/" in ref_path:
                                ref_path = ref_path.split("/api/")[0]
                            fwd_prefix = ref_path
                            
                    prefix = (raw_prefix or fwd_prefix or "").rstrip("/")
                    callback_path = f"{prefix}/api/public/zalo-callback"
                    redirect_uri = f"{protocol}://{host}{callback_path}"
                import urllib.parse
                import os
                import base64
                import hashlib
                code_verifier = base64.urlsafe_b64encode(os.urandom(32)).decode('utf-8').rstrip('=')
                sha256_digest = hashlib.sha256(code_verifier.encode('utf-8')).digest()
                code_challenge = base64.urlsafe_b64encode(sha256_digest).decode('utf-8').rstrip('=')
                
                auth_url = f"https://oauth.zaloapp.com/v4/permission?app_id={app_id}&redirect_uri={urllib.parse.quote(redirect_uri, safe='')}&code_challenge={code_challenge}&state=zalo_login"
                print(f"DEBUG ZALO OAUTH URL: {auth_url}")
                self.send_response(HTTPStatus.FOUND)
                self.send_header("Location", auth_url)
                self.send_header("Set-Cookie", f"zalo_code_verifier={code_verifier}; Path=/; HttpOnly; SameSite=Lax; Max-Age=300")
                self.end_headers()
                return

            if route == "/api/public/zalo-callback":
                query = parse_qs(parsed.query)
                code = str(query.get("code", [""])[0]).strip()
                if not code:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Missing code"})
                    return
                
                from qltpchay.config import load_system_config
                current_sys_config = load_system_config()
                zalo_config = current_sys_config.get("zalo_login", {})
                mock_mode = zalo_config.get("mock_test_mode")
                
                zalo_id = ""
                name = ""
                avatar = ""
                phone = ""
                
                if mock_mode and code == "MOCK_CODE":
                    zalo_id = "mock_zalo_123456"
                    name = "Khách Zalo Test"
                    phone = "0999999999"
                else:
                    import urllib.request
                    import urllib.error
                    import json
                    import urllib.parse
                    from http.cookies import SimpleCookie
                    
                    cookie_header = self.headers.get("Cookie") or ""
                    cookies = SimpleCookie(cookie_header)
                    code_verifier_cookie = cookies.get("zalo_code_verifier")
                    code_verifier = code_verifier_cookie.value if code_verifier_cookie else ""
                    
                    app_id = zalo_config.get("app_id")
                    secret_key = zalo_config.get("secret_key")
                    if not app_id or not secret_key:
                        self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Zalo config missing"})
                        return
                    
                    try:
                        # 1. Exchange code for access_token
                        data = urllib.parse.urlencode({
                            "app_id": app_id,
                            "grant_type": "authorization_code",
                            "code": code,
                            "code_verifier": code_verifier
                        }).encode("utf-8")
                        req = urllib.request.Request(
                            "https://oauth.zaloapp.com/v4/access_token",
                            data=data,
                            headers={"secret_key": secret_key, "Content-Type": "application/x-www-form-urlencoded"}
                        )
                        with urllib.request.urlopen(req) as response:
                            token_data = json.loads(response.read())
                        access_token = token_data.get("access_token")
                        if not access_token:
                            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Could not get access token"})
                            return
                        
                        # 2. Get user info
                        req = urllib.request.Request(
                            "https://graph.zalo.me/v2.0/me?fields=id,name,picture",
                            headers={"access_token": access_token}
                        )
                        with urllib.request.urlopen(req) as response:
                            user_data = json.loads(response.read())
                        
                        if user_data.get("error", 0) != 0:
                            self._send_json(HTTPStatus.BAD_REQUEST, {"error": user_data})
                            return
                            
                        zalo_id = str(user_data.get("id", ""))
                        name = user_data.get("name", "")
                        avatar = ""
                        avatar_dict = user_data.get("picture", {})
                        if isinstance(avatar_dict, dict) and "data" in avatar_dict:
                            avatar = avatar_dict["data"].get("url", "")
                            
                        phone = ""
                        
                    except urllib.error.HTTPError as e:
                        err_body = e.read().decode("utf-8", errors="ignore")
                        self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"HTTP {e.code}", "details": err_body})
                        return
                    except Exception as e:
                        self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(e)})
                        return

                if not zalo_id:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Could not get Zalo ID"})
                    return
                
                customer = store.upsert_zalo_customer(zalo_id=zalo_id, name=name, phone=phone, avatar_url=avatar)
                
                import json
                # Send HTML that saves to localStorage and redirects
                html = f"""<!DOCTYPE html>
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
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html.encode("utf-8"))))
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
                return

            if route.startswith("/api/") and self._is_login_enabled():
                session, expired = self._resolve_current_session()
                if not session:
                    self._send_json(
                        HTTPStatus.UNAUTHORIZED,
                        self._build_auth_required_payload(session_expired=expired),
                    )
                    return

            if route == "/api/products":
                self._send_json(
                    HTTPStatus.OK,
                    {"products": store.get_products(), "summary": store.get_summary()},
                )
                return

            if route == "/api/products/deleted":
                self._send_json(
                    HTTPStatus.OK,
                    {"products": store.get_deleted_products()},
                )
                return

            if route == "/api/products/history":
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["40"])[0]
                actor = query.get("actor", [""])[0]
                start_date = query.get("start_date", [None])[0]
                end_date = query.get("end_date", [None])[0]
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "history": store.get_product_history(
                            limit=int(limit),
                            actor=actor,
                            start_date=start_date,
                            end_date=end_date,
                        )
                    },
                )
                return

            if route == "/api/product-movements":
                query = parse_qs(parsed.query)
                product_id = query.get("product_id", [""])[0]
                from_date = query.get("from_date", [None])[0]
                to_date = query.get("to_date", [None])[0]
                movement_type = query.get("movement_type", [""])[0]
                keyword = query.get("keyword", [""])[0]
                try:
                    self._send_json(
                        HTTPStatus.OK,
                        store.get_product_movements(
                            product_id=int(product_id),
                            from_date=from_date,
                            to_date=to_date,
                            movement_type=movement_type,
                            keyword=keyword,
                        ),
                    )
                except (TypeError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if route == "/api/receipts/history":
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["40"])[0]
                receipt_type = query.get("receipt_type", [""])[0]
                start_date = query.get("start_date", [None])[0]
                end_date = query.get("end_date", [None])[0]
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "history": store.get_receipt_history(
                            limit=int(limit),
                            receipt_type=receipt_type,
                            start_date=start_date,
                            end_date=end_date,
                        )
                    },
                )
                return

            if route == "/api/transactions":
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["20"])[0]
                self._send_json(
                    HTTPStatus.OK,
                    {"transactions": store.get_transactions(limit=int(limit))},
                )
                return

            request_history_match = re.fullmatch(r"/api/orders/bulk-requests/([^/]+)/history", route)
            if request_history_match:
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["30"])[0]
                request_doc = store.get_bulk_order_request(request_history_match.group(1))
                if not request_doc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy yêu cầu xuất nhanh."})
                    return
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "request": request_doc,
                        "history": store.get_bulk_order_request_change_history(
                            request_history_match.group(1),
                            limit=int(limit),
                        ),
                    },
                )
                return

            cancel_request_history_match = re.fullmatch(r"/api/document-cancel-requests/([^/]+)/history", route)
            if cancel_request_history_match:
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["30"])[0]
                request_doc = store.get_document_cancel_request(cancel_request_history_match.group(1))
                if not request_doc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy yêu cầu hủy."})
                    return
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "request": request_doc,
                        "history": store.get_document_cancel_request_change_history(
                            cancel_request_history_match.group(1),
                            limit=int(limit),
                        ),
                    },
                )
                return

            order_history_match = re.fullmatch(r"/api/orders/([^/]+)/history", route)
            if order_history_match:
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["30"])[0]
                cart_id = order_history_match.group(1)
                carts = store.get_sync_state().get("carts", [])
                cart = next(
                    (entry for entry in carts if str(entry.get("id") or "").strip() == str(cart_id or "").strip()),
                    None,
                )
                if not cart:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy đơn hàng."})
                    return
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "cart": cart,
                        "history": store.get_cart_change_history(cart_id, limit=int(limit)),
                    },
                )
                return

            purchase_history_match = re.fullmatch(r"/api/purchases/([^/]+)/history", route)
            if purchase_history_match:
                query = parse_qs(parsed.query)
                limit = query.get("limit", ["30"])[0]
                purchase_id = purchase_history_match.group(1)
                purchases = store.get_sync_state().get("purchases", [])
                purchase = next(
                    (entry for entry in purchases if str(entry.get("id") or "").strip() == str(purchase_id or "").strip()),
                    None,
                )
                if not purchase:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy phiếu nhập."})
                    return
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "purchase": purchase,
                        "history": store.get_purchase_change_history(purchase_id, limit=int(limit)),
                    },
                )
                return

            if route == "/api/state":
                query = parse_qs(parsed.query)
                limit = query.get("transaction_limit", ["16"])[0]
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "app": self._get_app_info(),
                        "debug": self._get_debug_info(),
                        "pagination": self._get_pagination_info(),
                        "products": store.get_products(),
                        "summary": store.get_summary(),
                        "transactions": store.get_transactions(limit=int(limit)),
                        "runtime_version": store.get_runtime_version(),
                        "procurement": self._build_procurement_status_payload(),
                        "bulk_order_requests": store.list_bulk_order_requests(limit=30),
                        "document_cancel_requests": store.list_document_cancel_requests(limit=30),
                        **store.get_sync_state(),
                    },
                )
                return

            if route == "/api/runtime-version":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        **store.get_runtime_version(),
                        "app": self._get_app_info(),
                        "debug": self._get_debug_info(),
                        "pagination": self._get_pagination_info(),
                    },
                )
                return

            if route == "/api/procurement/status":
                self._send_json(HTTPStatus.OK, self._build_procurement_status_payload())
                return

            if route == "/api/procurement/planner":
                query = parse_qs(parsed.query)
                try:
                    planner = store.get_procurement_planner(
                        scope_type=query.get("scope", ["all"])[0],
                        scope_code=query.get("scope_code", query.get("cart_id", query.get("product_id", [""])))[0],
                        lock_timeout_minutes=self._get_procurement_lock_timeout_minutes(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            **planner,
                            "config": self._get_procurement_public_config(),
                            "permissions": self._get_procurement_permission_payload(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if route == "/api/reports/monthly":
                query = parse_qs(parsed.query)
                try:
                    months = int(query.get("months", ["6"])[0])
                    start_date = query.get("start_date", [None])[0]
                    end_date = query.get("end_date", [None])[0]
                    focus_month = query.get("focus_month", [None])[0]
                    payload = store.get_monthly_report(
                        months=months,
                        focus_month=focus_month,
                        start_date=start_date,
                        end_date=end_date,
                    )
                except ValueError:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Bộ lọc báo cáo không hợp lệ."})
                    return
                self._send_json(HTTPStatus.OK, payload)
                return

            if route.startswith("/api/admin/"):
                if not self._require_admin():
                    return

                if route == "/api/admin/public-web-config":
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "public_web": (system_config or {}).get("public_web", {}),
                            "zalo_login": (system_config or {}).get("zalo_login", {})
                        },
                    )
                    return

                # #Issue144: Expose mail settings to Master Admin with the password redacted.
                if route == "/api/admin/mail-config":
                    self._send_json(
                        HTTPStatus.OK,
                        {"mail": _public_mail_config(mail_config), "environment": constants.APP_ENV},
                    )
                    return

                if route == "/api/admin/legacy-audit":
                    self._send_json(
                        HTTPStatus.OK,
                        store.get_legacy_data_audit(),
                    )
                    return

                # Pha 2: Manager Operations Portal history
                if route == "/api/admin/operations/history":
                    query = parse_qs(parsed.query)
                    try:
                        limit = int(query.get("limit", ["30"])[0])
                    except ValueError:
                        limit = 30
                    self._send_json(
                        HTTPStatus.OK,
                        {"history": store.list_operations_batch_history(limit=limit)},
                    )
                    return

                if route == "/api/admin/backup":
                    backup_path = store.create_database_backup()
                    self._send_binary_file(
                        backup_path,
                        content_type="application/octet-stream",
                        download_name=backup_path.name,
                    )
                    return

                export_match = re.fullmatch(r"/api/admin/export/(products|customers|suppliers)", route)
                if export_match:
                    entity_type = export_match.group(1)
                    query = parse_qs(parsed.query)
                    export_format = str(query.get("format", ["json"])[0]).strip().lower()
                    if export_format not in {"json", "csv"}:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Định dạng export không hợp lệ. Chỉ hỗ trợ json/csv."})
                        return
                    payload = store.export_master_data(entity_type)
                    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
                    if export_format == "csv":
                        self._send_binary(
                            HTTPStatus.OK,
                            self._build_master_csv_bytes(entity_type, payload.get("records", [])),
                            content_type="text/csv; charset=utf-8",
                            download_name=f"{entity_type}-master-{timestamp}.csv",
                        )
                    else:
                        self._send_binary(
                            HTTPStatus.OK,
                            json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"),
                            content_type="application/json; charset=utf-8",
                            download_name=f"{entity_type}-master-{timestamp}.json",
                        )
                    return

            if route == "/api/reports/debts":
                if not self._require_authenticated_session():
                    return
                self._send_json(HTTPStatus.OK, store.get_debt_summary())
                return

            if route == "/api/expenses":
                if not self._require_authenticated_session():
                    return
                query = parse_qs(parsed.query)
                self._send_json(HTTPStatus.OK, {
                    "expenses": store.list_operating_expenses(
                        date_from=str(query.get("date_from", [""])[0]),
                        date_to=str(query.get("date_to", [""])[0]),
                    )
                })
                return

            if route == "/api/reports/net-profit":
                if not self._require_authenticated_session():
                    return
                query = parse_qs(parsed.query)
                self._send_json(HTTPStatus.OK, store.get_net_profit_summary(
                    date_from=str(query.get("date_from", [""])[0]),
                    date_to=str(query.get("date_to", [""])[0]),
                ))
                return

            zalo_bill_match = re.fullmatch(r"/api/orders/([^/]+)/zalo-bill", route)
            if zalo_bill_match:
                if not self._require_authenticated_session():
                    return
                try:
                    self._send_json(HTTPStatus.OK, store.format_zalo_bill(zalo_bill_match.group(1)))
                except ValueError as exc:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
                return

            if route == "/api/inventory/expiring-batches":
                if not self._require_authenticated_session():
                    return
                query = parse_qs(parsed.query)
                try:
                    within_days = int(query.get("within_days", ["7"])[0])
                except ValueError:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Tham số within_days không hợp lệ."})
                    return
                self._send_json(HTTPStatus.OK, store.get_expiring_batches(within_days=within_days))
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy tài nguyên."})

        def do_POST(self) -> None:
            log_info(f"POST {self.path}")
            try:
                self._do_POST_internal()
            except Exception as e:
                log_error(f"Error in do_POST for {self.path}: {e}", exc_info=True)
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Lỗi hệ thống nội bộ."})

        def _do_POST_internal(self) -> None:
            route = self._normalize_route_path(self.path)
            
            if route == "/api/admin/zalo-groups":
                try:
                    payload = self._read_json_body()
                    group_id = str(payload.get("id") or "").strip()
                    name = str(payload.get("name") or "").strip()
                    zalo_url = str(payload.get("zalo_url") or "").strip()
                    if not group_id:
                        import secrets
                        group_id = f"zg_{secrets.token_hex(4)}"
                    if not name:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Tên nhóm là bắt buộc."})
                        return
                    group = store.upsert_zalo_group(group_id, name, zalo_url, is_active=1)
                    self._send_json(HTTPStatus.OK, {"message": "Đã lưu nhóm Zalo.", "zalo_group": group})
                except Exception as exc:
                    self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
                return
            if route == "/api/session/login":
                try:
                    payload = self._read_json_body()
                    password = str(payload.get("password", "")).strip()
                    account_type = str(payload.get("account_type", "") or payload.get("accountType", "")).strip()
                    if account_type:
                        session_data = admin_sessions.login_by_account_type(account_type, password)
                    else:
                        session_data = admin_sessions.login(
                            str(payload.get("username", "")).strip(),
                            password,
                        )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã đăng nhập hệ thống.",
                            **self._get_session_status_payload(session_token=session_data["token"]),
                        },
                        extra_headers=self._build_session_cookie_headers(session_data["token"], session_data.get("role")),
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
                return

            if route == "/api/session/logout":
                admin_sessions.logout(self._get_session_token())
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "message": "Đã đăng xuất hệ thống.",
                        **self._get_session_status_payload(session_token=""),
                    },
                    extra_headers=self._build_logout_cookie_headers(),
                )
                return

            if route == "/api/admin/login":
                try:
                    payload = self._read_json_body()
                    session_data = admin_sessions.login(
                        str(payload.get("username", "")).strip(),
                        str(payload.get("password", "")).strip(),
                        require_admin=True,
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã đăng nhập Master Admin.",
                            **self._get_session_status_payload(session_token=session_data["token"]),
                        },
                        extra_headers=self._build_session_cookie_headers(session_data["token"], session_data.get("role")),
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
                return

            if route == "/api/admin/logout":
                admin_sessions.logout(self._get_session_token())
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "message": "Đã đăng xuất Master Admin.",
                        **self._get_session_status_payload(session_token=""),
                    },
                    extra_headers=self._build_logout_cookie_headers(),
                )
                return

            if route == "/api/public/orders":
                try:
                    payload = self._read_json_body()
                    from qltpchay.config import load_system_config
                    current_sys_config = load_system_config()
                    zalo_config = current_sys_config.get("zalo_login", {})
                    if zalo_config.get("require_zalo_login", True) and not payload.get("zalo_id"):
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": "Hệ thống yêu cầu đăng nhập bằng Zalo để xác thực đặt hàng."}
                        )
                        return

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
                    self._send_json(HTTPStatus.CREATED, result)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                except Exception as exc:
                    self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"Lỗi hệ thống: {exc}"})
                return

            if route.startswith("/api/") and self._is_login_enabled() and not self._require_authenticated_session():
                return

            if route.startswith("/api/admin/"):
                if not self._require_admin():
                    return

                # Issue #144: Send a diagnostic message only to the recipients configured server-side.
                if route == "/api/admin/test-mail":
                    # #Issue144: Return only mail diagnostics that help Master Admin verify the attempt; never expose credentials.
                    tested_at = datetime.now().astimezone().isoformat(timespec="seconds")
                    recipients = [
                        str(email or "").strip()
                        for email in (mail_config.get("to_emails") or [])
                        if str(email or "").strip()
                    ]
                    security = (
                        "SSL/TLS"
                        if mail_config.get("use_ssl")
                        else "STARTTLS"
                        if mail_config.get("use_tls")
                        else "Không mã hóa"
                    )
                    diagnostics = {
                        "tested_at": tested_at,
                        "environment": constants.APP_ENV,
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
                        actor = self._get_current_username() or "unknown"
                        log_error(f"Master Admin mail test failed for {actor}.", exc_info=True)
                        self._send_json(
                            HTTPStatus.BAD_GATEWAY,
                            {
                                "error": "Không gửi được email thử. Hãy kiểm tra cấu hình SMTP và log máy chủ.",
                                "result": {**diagnostics, "status": "failed"},
                            },
                        )
                        return

                    if mail_result.get("skipped"):
                        reason = mail_result.get("reason")
                        message = (
                            "Gửi mail đang bị tắt trong cấu hình."
                            if reason == "disabled"
                            else "Cấu hình mail còn thiếu máy chủ SMTP, địa chỉ gửi hoặc người nhận."
                        )
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": message, "skipped": True, "result": {**diagnostics, "status": "skipped"}},
                        )
                        return

                    recipient_count = int(mail_result.get("recipient_count") or 0)
                    actor = self._get_current_username() or "unknown"
                    log_info(f"Master Admin {actor} sent a test email to {recipient_count} configured recipient(s).")
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Máy chủ SMTP đã nhận email thử.",
                            # Keep the original top-level count for clients that may still have cached frontend assets.
                            "recipient_count": recipient_count,
                            "result": {**diagnostics, "status": "sent", "recipient_count": recipient_count},
                        },
                    )
                    return

                if route == "/api/admin/orders/edit-locked":
                    if not (system_config or {}).get("EnableAdminLockedEdit", False):
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": "Tính năng Master Admin sửa chứng từ đã khóa đang bị tắt trong cấu hình hệ thống."}
                        )
                        return
                    try:
                        payload = self._read_json_body()
                        result = store.admin_edit_locked_order(
                            cart_id=str(payload.get("cart", {}).get("id") or ""),
                            cart_payload=payload.get("cart") or {},
                            admin_edit_reason=str(payload.get("adminEditReason") or ""),
                            actor_username=self._get_current_actor_name(),
                            actor_role=self._get_current_role(),
                        )
                        self._send_json(HTTPStatus.OK, result)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                if route == "/api/admin/purchases/edit-locked":
                    if not (system_config or {}).get("EnableAdminLockedEdit", False):
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": "Tính năng Master Admin sửa chứng từ đã khóa đang bị tắt trong cấu hình hệ thống."}
                        )
                        return
                    try:
                        payload = self._read_json_body()
                        result = store.admin_edit_locked_purchase(
                            purchase_id=str(payload.get("purchase", {}).get("id") or ""),
                            purchase_payload=payload.get("purchase") or {},
                            admin_edit_reason=str(payload.get("adminEditReason") or ""),
                            actor_username=self._get_current_actor_name(),
                            actor_role=self._get_current_role(),
                        )
                        self._send_json(HTTPStatus.OK, result)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return


                # #Issue144: Persist editable SMTP settings while retaining a saved password when the field is blank.
                if route == "/api/admin/mail-config":
                    if system_config is None:
                        self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Hệ thống chưa tải cấu hình."})
                        return
                    try:
                        payload = self._read_json_body()
                        if not isinstance(payload, dict):
                            raise ValueError("Cấu hình mail không hợp lệ.")
                        recipients = payload.get("to_emails", [])
                        if not isinstance(recipients, list):
                            raise ValueError("Danh sách người nhận không hợp lệ.")
                        try:
                            smtp_port = int(payload.get("smtp_port") or 587)
                        except (TypeError, ValueError) as exc:
                            raise ValueError("Cổng SMTP phải là số từ 1 đến 65535.") from exc
                        if not 1 <= smtp_port <= 65535:
                            raise ValueError("Cổng SMTP phải là số từ 1 đến 65535.")
                        use_tls = bool(payload.get("use_tls"))
                        use_ssl = bool(payload.get("use_ssl"))
                        if use_tls and use_ssl:
                            raise ValueError("Chỉ chọn một chế độ bảo mật: STARTTLS hoặc SSL/TLS.")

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
                        normalized_mail_config = _normalize_mail_config(raw_mail_config, raw_mail_config)
                        saved_config = {**system_config, "mail": normalized_mail_config}
                        config_path = Path(system_config.get("config_path") or constants.CONFIG_PATH)
                        persist_system_config(saved_config, config_path=config_path)

                        mail_config.clear()
                        mail_config.update(normalized_mail_config)
                        system_config["mail"] = mail_config
                        actor = self._get_current_username() or "unknown"
                        log_info(f"Master Admin {actor} updated mail configuration.")
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã lưu cấu hình gửi mail.",
                                "mail": _public_mail_config(mail_config),
                                "environment": constants.APP_ENV,
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    except Exception:
                        log_error("Master Admin mail configuration save failed.", exc_info=True)
                        self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Không lưu được cấu hình gửi mail."})
                    return

                if route == "/api/admin/public-web-config":
                    try:
                        payload = self._read_json_body()
                        from qltpchay.config import _normalize_public_web_config, save_system_config
                        
                        if system_config is not None:
                            current_public_web = system_config.get("public_web", {})
                            updated_public_web = {
                                **current_public_web,
                                **payload
                            }
                            normalized = _normalize_public_web_config(updated_public_web)
                            system_config["public_web"] = normalized
                            save_system_config(
                                system_config,
                                config_path=Path(system_config.get("config_path") or constants.CONFIG_PATH),
                            )
                            
                            self._send_json(HTTPStatus.OK, {
                                "message": "Đã lưu cấu hình Public Web.",
                                "public_web": normalized
                            })
                        else:
                            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Hệ thống chưa tải cấu hình."})
                    except Exception as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                if route == "/api/admin/legacy-audit/apply-safe-fixes":
                    result = store.apply_safe_legacy_fixes(
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": result["message"],
                            "counts": result["counts"],
                            "audit": result["audit"],
                        },
                    )
                    return

                if route == "/api/admin/legacy-audit/link-purchase-receipt":
                    try:
                        payload = self._read_json_body()
                        result = store.attach_purchase_receipt_code(
                            payload.get("purchase_id", ""),
                            payload.get("receipt_code", ""),
                            actor=self._get_current_actor_name(),
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": result["message"],
                                "purchase": result["purchase"],
                                "purchases": result["purchases"],
                                "audit": result["audit"],
                                "summary": store.get_summary(),
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                if route == "/api/admin/legacy-audit/link-purchase-source":
                    try:
                        payload = self._read_json_body()
                        result = store.attach_purchase_source_cart(
                            payload.get("purchase_id", ""),
                            payload.get("cart_id", ""),
                            actor=self._get_current_actor_name(),
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": result["message"],
                                "purchase": result["purchase"],
                                "purchases": result["purchases"],
                                "audit": result["audit"],
                                "summary": store.get_summary(),
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                import_match = re.fullmatch(r"/api/admin/import/(products|customers|suppliers)", route)
                if import_match:
                    try:
                        payload = self._read_json_body()
                        import_entity_type = import_match.group(1)
                        self._validate_import_entity_match(import_entity_type, payload)
                        import_format = str(payload.get("format") or "json").strip().lower()
                        if import_format == "json":
                            records = payload.get("records", [])
                        elif import_format == "csv":
                            records = self._parse_master_csv_records(
                                import_entity_type,
                                str(payload.get("content") or ""),
                            )
                        else:
                            raise ValueError("Định dạng import không hợp lệ. Chỉ hỗ trợ json/csv.")
                        if not isinstance(records, list):
                            raise ValueError("Dữ liệu import không hợp lệ.")
                        if not records:
                            raise ValueError("File import không có bản ghi hợp lệ.")
                        result = store.import_master_data(
                            import_entity_type,
                            records,
                            actor=self._get_current_actor_name(),
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã import dữ liệu master.",
                                "result": result,
                                "summary": store.get_summary(),
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                # Pha 2: Manager Operations Portal preview/commit
                if route == "/api/admin/operations/preview":
                    try:
                        payload = self._read_json_body()
                        op_type = str(payload.get("operation_type") or "products").strip().lower()
                        import_format = str(payload.get("format") or "json").strip().lower()
                        if import_format == "json":
                            records = payload.get("records", [])
                        elif import_format == "csv":
                            records = self._parse_master_csv_records(
                                "products",
                                str(payload.get("content") or ""),
                            )
                        else:
                            raise ValueError("Định dạng dữ liệu không hợp lệ. Chỉ hỗ trợ json/csv.")
                        preview = store.preview_operations_batch(records, operation_type=op_type)
                        self._send_json(HTTPStatus.OK, preview)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                if route == "/api/admin/operations/commit":
                    try:
                        payload = self._read_json_body()
                        op_type = str(payload.get("operation_type") or "products").strip().lower()
                        import_format = str(payload.get("format") or "json").strip().lower()
                        if import_format == "json":
                            records = payload.get("records", [])
                        elif import_format == "csv":
                            records = self._parse_master_csv_records(
                                "products",
                                str(payload.get("content") or ""),
                            )
                        else:
                            raise ValueError("Định dạng dữ liệu không hợp lệ. Chỉ hỗ trợ json/csv.")
                        note = str(payload.get("note") or "").strip()
                        committed = store.commit_operations_batch(
                            records,
                            operation_type=op_type,
                            actor=self._get_current_actor_name(),
                            note=note,
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": f"Đã thực thi đợt vận hành {committed['batch_code']}.",
                                **committed,
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                if route == "/api/admin/restore":
                    try:
                        payload = self._read_json_body()
                        encoded = payload.get("content_base64", "")
                        if not encoded:
                            raise ValueError("Thiếu file restore.")
                        raw_bytes = base64.b64decode(encoded)
                        previous_backup = store.restore_database_from_bytes(raw_bytes)
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã restore database toàn hệ thống.",
                                "previous_backup": previous_backup.name,
                            },
                        )
                    except (ValueError, base64.binascii.Error) as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

            if route.startswith("/api/procurement/"):
                if not self._require_procurement_manager():
                    return
                try:
                    payload = self._read_json_body()
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                try:
                    if route == "/api/procurement/batch/start":
                        try:
                            result = store.start_procurement_batch(
                                username=self._get_current_username() or "",
                                role=self._get_current_role(),
                                lock_timeout_minutes=self._get_procurement_lock_timeout_minutes(),
                            )
                        except ProcurementBatchStartConflictError as exc:
                            self._send_json(
                                HTTPStatus.BAD_REQUEST,
                                {
                                    "error": str(exc),
                                    "code": "procurement_batch_start_conflicts",
                                    "conflicts": exc.conflicts,
                                },
                            )
                            return
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã bắt đầu kỳ gom nhập.",
                                **self._build_procurement_status_payload(status_override=result),
                            },
                        )
                        return

                    if route == "/api/procurement/batch/finish":
                        result = store.finish_procurement_batch(
                            username=self._get_current_username() or "",
                            role=self._get_current_role(),
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã kết thúc kỳ gom nhập.",
                                **self._build_procurement_status_payload(status_override=result),
                            },
                        )
                        return

                    if route == "/api/procurement/batch/refresh-lock":
                        result = store.refresh_procurement_batch_lock(
                            username=self._get_current_username() or "",
                            role=self._get_current_role(),
                            lock_timeout_minutes=self._get_procurement_lock_timeout_minutes(),
                        )
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "message": "Đã gia hạn khóa kỳ gom nhập.",
                                **self._build_procurement_status_payload(status_override=result),
                            },
                        )
                        return

                    if route == "/api/procurement/purchases/create-draft":
                        result = store.create_procurement_purchase_for_product(
                            product_id=int(payload.get("product_id", 0)),
                            quantity=payload.get("quantity", 0),
                            supplier_name=payload.get("supplier_name", ""),
                            actor=self._get_current_username() or "",
                            role=self._get_current_role(),
                            scope_type=payload.get("scope_type", "all"),
                            scope_code=payload.get("scope_code", ""),
                        )
                        self._send_json(
                            HTTPStatus.CREATED,
                            {
                                "message": "Đã tạo phiếu nhập từ kỳ gom nhập.",
                                "purchase": result["purchase"],
                                "purchases": result["purchases"],
                                "planner": result["planner"],
                                "summary": store.get_summary(),
                            },
                        )
                        return

                    if route == "/api/procurement/purchases/create-drafts":
                        result = store.create_procurement_purchases(
                            lines=payload.get("lines", []),
                            actor=self._get_current_username() or "",
                            role=self._get_current_role(),
                            scope_type=payload.get("scope_type", "all"),
                            scope_code=payload.get("scope_code", ""),
                        )
                        created_count = len(result.get("created_purchases") or [])
                        self._send_json(
                            HTTPStatus.CREATED,
                            {
                                "message": f"Đã tạo/cập nhật {created_count} phiếu nhập từ kỳ gom nhập.",
                                "created_purchases": result["created_purchases"],
                                "created_purchase_ids": result["created_purchase_ids"],
                                "skipped": result["skipped"],
                                "purchases": result["purchases"],
                                "planner": result["planner"],
                                "summary": store.get_summary(),
                            },
                        )
                        return

                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy API."})
                except (TypeError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            restore_match = re.fullmatch(r"/api/products/(\d+)/restore", route)
            if restore_match:
                try:
                    product = store.restore_product(
                        restore_match.group(1),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã khôi phục sản phẩm.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if route == "/api/products/images/upload":
                try:
                    # Issue: 'parsed' chỉ có trong do_GET, phải parse URL riêng ở đây
                    from urllib.parse import urlparse, parse_qs as _parse_qs
                    _parsed = urlparse(self.path)
                    filename = _parse_qs(_parsed.query).get("filename", ["image.jpg"])[0]
                    payload = self._read_binary_body()
                    ext = Path(filename).suffix
                    if ext.lower() not in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"]:
                        ext = ".jpg"
                    if ext.lower() != ".svg":
                        payload, optimized_ext = helpers.resize_image_bytes(payload, max_dim=1024)
                        if optimized_ext:
                            ext = optimized_ext
                    import uuid
                    unique_name = f"{uuid.uuid4().hex}{ext}"
                    image_dir = constants.DATA_DIR / "images" / "products"
                    image_dir.mkdir(parents=True, exist_ok=True)
                    (image_dir / unique_name).write_bytes(payload)
                    _parsed = urlparse(self.path)
                    base_path = ""
                    api_idx = _parsed.path.find("/api/")
                    if api_idx > 0:
                        base_path = _parsed.path[:api_idx]
                        
                    scheme = self.headers.get("X-Forwarded-Proto", "http")
                    # Support multiple comma-separated schemes in X-Forwarded-Proto just in case
                    if "," in scheme:
                        scheme = scheme.split(",")[0].strip()
                    host = self.headers.get("Host", "127.0.0.1:4000")
                    
                    relative_url = f"/images/products/{unique_name}"
                    self._send_json(HTTPStatus.OK, {"url": relative_url})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            try:
                payload = self._read_json_body()
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            try:

                if route == "/api/products":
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
                        actor=self._get_current_actor_name(),
                        unit_conversions=payload.get("unit_conversions"),
                        default_purchase_unit=payload.get("default_purchase_unit"),
                        default_sale_unit=payload.get("default_sale_unit"),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã thêm sản phẩm.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/transactions":
                    if not self._require_inventory_adjust_permission():
                        return
                    transaction = store.create_transaction(
                        product_id=int(payload.get("product_id", 0)),
                        transaction_type=payload.get("transaction_type"),
                        quantity=payload.get("quantity"),
                        note=payload.get("note", ""),
                        adjustment_reason=payload.get("adjustment_reason", ""),
                        actor=self._get_current_username() or "",
                        batch_code=payload.get("batch_code", ""),
                        expiry_date=payload.get("expiry_date"),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã cập nhật tồn kho.",
                            "transaction": transaction,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/orders/checkout":
                    order = store.create_checkout_order(
                        customer_name=payload.get("customer_name"),
                        items=payload.get("items", []),
                        note=payload.get("note", ""),
                        discount_amount=payload.get("discount_amount", 0),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã chốt giỏ hàng và xuất kho.",
                            "order": order,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/orders/quick-create":
                    wants_zero = bool(payload.get("allow_zero_price") or payload.get("is_gift"))
                    actor_name = self._get_current_username() or ""
                    if wants_zero and not actor_name and self.server.system_config.get("EnableLogin"):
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
                        actor_username=actor_name,
                        allow_zero_price=wants_zero,
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": result["message"],
                            "cart": result["cart"],
                            "order": result["order"],
                            "quick_summary": result["summary"],
                            "carts": result["carts"],
                            "customers": result["customers"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/orders/commit":
                    result = store.commit_cart_order(
                        payload.get("cart_id", ""),
                        actor=self._get_current_username() or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã chốt đơn.",
                            "cart": result["cart"],
                            "order": {
                                "order_code": result["order_code"],
                                "committed_at": result["committed_at"],
                            },
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/orders/bulk-create":
                    mode = str(payload.get("mode") or "").strip()
                    if self._is_login_enabled():
                        session, expired = self._resolve_current_session()
                        if expired:
                            self._send_json(
                                HTTPStatus.UNAUTHORIZED,
                                self._build_auth_required_payload(session_expired=True),
                            )
                            return
                        if not session:
                            self._send_json(HTTPStatus.UNAUTHORIZED, self._build_auth_required_payload())
                            return
                    if mode == "commit_valid":
                        if not self._has_named_permission("bulk_order_commit"):
                            self._send_json(
                                HTTPStatus.UNAUTHORIZED,
                                {"error": "Tài khoản này không có quyền chốt nhiều đơn."},
                            )
                            return
                    elif self._is_login_enabled() and not (
                        self._has_named_permission("bulk_order_create")
                        or self._has_named_permission("bulk_order_commit")
                    ):
                        self._send_json(
                            HTTPStatus.UNAUTHORIZED,
                            {"error": "Tài khoản này không có quyền tạo nhiều đơn."},
                        )
                        return

                    can_manage_requests = self._has_named_permission("order_batch_manage")
                    approval_required = self._is_login_enabled() and not can_manage_requests
                    request_id = payload.get("request_id") or payload.get("requestId") or ""
                    orders = payload.get("orders") or []
                    allow_duplicates = bool(payload.get("allow_duplicates") or payload.get("allowDuplicates"))
                    try:
                        if approval_required:
                            result = store.create_bulk_order_request(
                                mode=mode,
                                request_id=request_id,
                                orders=orders,
                                actor=self._get_current_username() or "",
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
                                actor=self._get_current_username() or "",
                                allow_duplicates=allow_duplicates,
                            )
                            message = (
                                "Đã chốt các đơn hợp lệ."
                                if mode == "commit_valid"
                                else "Đã lưu các đơn nháp."
                            )
                    except BulkOrderRequestDuplicateError as exc:
                        self._send_json(
                            HTTPStatus.CONFLICT,
                            {
                                "error": str(exc),
                                "code": "bulk_order_duplicate_request",
                                "duplicates": exc.duplicates,
                                "approval_required": approval_required,
                                "can_continue": can_manage_requests,
                            },
                        )
                        return

                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": message,
                            **result,
                            "inventory_summary": store.get_summary(),
                        },
                    )
                    return

                request_approve_match = re.fullmatch(r"/api/orders/bulk-requests/([^/]+)/approve", route)
                if request_approve_match:
                    if not self._require_named_permission(
                        "order_batch_manage",
                        "Tài khoản này không có quyền duyệt yêu cầu xuất nhanh.",
                    ):
                        return
                    request_doc = store.approve_bulk_order_request(
                        request_approve_match.group(1),
                        actor=self._get_current_username() or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã approve yêu cầu xuất nhanh.",
                            "request": request_doc,
                            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
                        },
                    )
                    return

                request_reject_match = re.fullmatch(r"/api/orders/bulk-requests/([^/]+)/reject", route)
                if request_reject_match:
                    if not self._require_named_permission(
                        "order_batch_manage",
                        "Tài khoản này không có quyền từ chối yêu cầu xuất nhanh.",
                    ):
                        return
                    request_doc = store.reject_bulk_order_request(
                        request_reject_match.group(1),
                        actor=self._get_current_username() or "",
                        reason=payload.get("reason") or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã reject yêu cầu xuất nhanh.",
                            "request": request_doc,
                            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
                        },
                    )
                    return

                request_delete_match = re.fullmatch(r"/api/orders/bulk-requests/([^/]+)/delete", route)
                if request_delete_match:
                    request_id = request_delete_match.group(1)
                    request_doc = store.get_bulk_order_request(request_id)
                    if not request_doc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy yêu cầu xuất nhanh."})
                        return
                    current_username = self._get_current_username() or ""
                    can_manage_requests = self._has_named_permission("order_batch_manage")
                    if not (
                        can_manage_requests
                        or current_username == str(request_doc.get("requested_by") or "").strip()
                    ):
                        self._send_json(
                            HTTPStatus.UNAUTHORIZED,
                            {"error": "Chỉ owner hoặc user quản lý mới được xóa yêu cầu xuất nhanh này."},
                        )
                        return
                    deleted_request = store.delete_bulk_order_request(
                        request_id,
                        actor=current_username,
                        can_manage=can_manage_requests,
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã xóa yêu cầu xuất nhanh chờ duyệt.",
                            "request": deleted_request,
                            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
                        },
                    )
                    return

                request_process_match = re.fullmatch(r"/api/orders/bulk-requests/([^/]+)/process", route)
                if request_process_match:
                    request_id = request_process_match.group(1)
                    request_doc = store.get_bulk_order_request(request_id)
                    if not request_doc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Không tìm thấy yêu cầu xuất nhanh."})
                        return
                    current_username = self._get_current_username() or ""
                    if not (
                        self._has_named_permission("order_batch_manage")
                        or current_username == str(request_doc.get("requested_by") or "").strip()
                    ):
                        self._send_json(
                            HTTPStatus.UNAUTHORIZED,
                            {"error": "Tài khoản này không có quyền xử lý yêu cầu xuất nhanh đã duyệt."},
                        )
                        return
                    result = store.process_bulk_order_request(
                        request_id,
                        actor=current_username,
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã xử lý yêu cầu xuất nhanh đã duyệt.",
                            **result,
                            "bulk_order_requests": store.list_bulk_order_requests(limit=30),
                            "inventory_summary": store.get_summary(),
                        },
                    )
                    return

                order_cancel_request_match = re.fullmatch(r"/api/orders/([^/]+)/cancel-request", route)
                if order_cancel_request_match:
                    if not self._is_login_enabled():
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": "Cần bật EnableLogin để dùng luồng hủy có phê duyệt."},
                        )
                        return
                    request_doc = store.create_document_cancel_request(
                        document_type="order",
                        document_id=order_cancel_request_match.group(1),
                        reason=payload.get("reason", ""),
                        actor=self._get_current_username() or "",
                    )
                    mail_result = self._send_document_cancel_request_notification(request_doc)
                    response_payload = {
                        "message": "Đã gửi yêu cầu hủy đơn chờ phê duyệt.",
                        "request": request_doc,
                        "mail_notification": mail_result,
                        "document_cancel_requests": store.list_document_cancel_requests(limit=30),
                    }
                    if mail_result.get("sent"):
                        response_payload["notification_message"] = "Đã gửi mail thông báo phê duyệt."
                    elif not mail_result.get("skipped"):
                        response_payload["notification_warning"] = "Không gửi được mail thông báo, nhưng yêu cầu hủy đã được lưu."
                    self._send_json(HTTPStatus.CREATED, response_payload)
                    return

                purchase_cancel_request_match = re.fullmatch(r"/api/purchases/([^/]+)/cancel-request", route)
                if purchase_cancel_request_match:
                    if not self._is_login_enabled():
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"error": "Cần bật EnableLogin để dùng luồng hủy có phê duyệt."},
                        )
                        return
                    request_doc = store.create_document_cancel_request(
                        document_type="purchase",
                        document_id=purchase_cancel_request_match.group(1),
                        reason=payload.get("reason", ""),
                        actor=self._get_current_username() or "",
                    )
                    mail_result = self._send_document_cancel_request_notification(request_doc)
                    response_payload = {
                        "message": "Đã gửi yêu cầu hủy phiếu nhập chờ phê duyệt.",
                        "request": request_doc,
                        "mail_notification": mail_result,
                        "document_cancel_requests": store.list_document_cancel_requests(limit=30),
                    }
                    if mail_result.get("sent"):
                        response_payload["notification_message"] = "Đã gửi mail thông báo phê duyệt."
                    elif not mail_result.get("skipped"):
                        response_payload["notification_warning"] = "Không gửi được mail thông báo, nhưng yêu cầu hủy đã được lưu."
                    self._send_json(HTTPStatus.CREATED, response_payload)
                    return

                cancel_request_approve_match = re.fullmatch(r"/api/document-cancel-requests/([^/]+)/approve", route)
                if cancel_request_approve_match:
                    if not self._require_document_cancel_approval_permission():
                        return
                    result = store.approve_document_cancel_request(
                        cancel_request_approve_match.group(1),
                        actor=self._get_current_username() or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã duyệt và hủy chứng từ.",
                            **result,
                            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
                            "summary": store.get_summary(),
                            **store.get_sync_state(),
                        },
                    )
                    return

                cancel_request_reject_match = re.fullmatch(r"/api/document-cancel-requests/([^/]+)/reject", route)
                if cancel_request_reject_match:
                    if not self._require_document_cancel_approval_permission():
                        return
                    request_doc = store.reject_document_cancel_request(
                        cancel_request_reject_match.group(1),
                        actor=self._get_current_username() or "",
                        reason=payload.get("reason", ""),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã từ chối yêu cầu hủy chứng từ.",
                            "request": request_doc,
                            "document_cancel_requests": store.list_document_cancel_requests(limit=30),
                        },
                    )
                    return

                if route == "/api/orders/ship":
                    # Issue 169: Chuyển ngày xuất hàng được chọn xuống store
                    result = store.ship_cart_order(
                        payload.get("cart_id", ""),
                        actor=self._get_current_username() or "",
                        shipped_at=payload.get("shipped_at", ""),
                        ship_date=payload.get("ship_date", ""),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã xuất hàng.",
                            "cart": result["cart"],
                            "order": result["order"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/purchases/receive":
                    # Issue 169: Chuyển ngày nhập kho được chọn xuống store
                    result = store.receive_purchase(
                        payload.get("purchase_id", ""),
                        discount_amount=payload.get("discount_amount"),
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                        received_at=payload.get("received_at", ""),
                        received_date=payload.get("received_date", ""),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": result["message"],
                            "receipt": result["receipt"],
                            "purchase": result["purchase"],
                            "purchases": result["purchases"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/purchases/quick-create":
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
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                        target_purchase_id=payload.get("target_purchase_id", ""),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": result["message"],
                            "purchase": result["purchase"],
                            "receipt": result["receipt"],
                            "quick_summary": result["summary"],
                            "purchases": result["purchases"],
                            "suppliers": result["suppliers"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/purchases/mark-paid":
                    result = store.mark_purchase_paid(
                        payload.get("purchase_id", ""),
                        discount_amount=payload.get("discount_amount"),
                        paid_at=payload.get("paid_at"),
                        payment_method=payload.get("payment_method", ""),
                        payment_note=payload.get("payment_note", ""),
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": result["message"],
                            "purchase": result["purchase"],
                            "purchases": result["purchases"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/purchases/payment":
                    result = store.update_purchase_payment(
                        payload.get("purchase_id", ""),
                        discount_amount=payload.get("discount_amount"),
                        paid_at=payload.get("paid_at"),
                        paid_amount=payload.get("paid_amount"),
                        payment_method=payload.get("payment_method", ""),
                        payment_note=payload.get("payment_note", ""),
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": result["message"],
                            "purchase": result["purchase"],
                            "purchases": result["purchases"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/carts/item":
                    # #Issue133: Auth is checked above; only the specified cart line is written.
                    try:
                        result = store.update_cart_item(
                            payload.get("cart_id", ""), payload.get("item_id", ""), payload,
                            actor=self._get_current_actor_name(),
                        )
                    except SyncConflictError as exc:
                        self._send_json(HTTPStatus.CONFLICT, {"error": str(exc), "conflict": True})
                        return
                    self._send_json(HTTPStatus.OK, result)
                    return

                if route == "/api/carts/payment":
                    result = store.update_cart_payment(
                        payload.get("cart_id", ""),
                        payment_status=payload.get("payment_status", "paid"),
                        paid_at=payload.get("paid_at"),
                        paid_amount=payload.get("paid_amount"),
                        payment_method=payload.get("payment_method", ""),
                        payment_note=payload.get("payment_note", ""),
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": result["message"],
                            "cart": result["cart"],
                            "carts": result["carts"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/expenses":
                    expense = store.create_operating_expense(
                        category=payload.get("category", "ship"),
                        amount=payload.get("amount", 0),
                        expense_date=payload.get("expense_date", ""),
                        note=payload.get("note", ""),
                        related_order_code=payload.get("related_order_code", ""),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(HTTPStatus.CREATED, {"message": "Đã ghi nhận chi phí.", "expense": expense})
                    return

                if route == "/api/inventory/stocktake":
                    if not self._require_inventory_adjust_permission():
                        return
                    result = store.create_batch_stocktake_receipt(
                        items=payload.get("items", []),
                        reason=payload.get("reason", "Kiểm kê kho theo đợt"),
                        actor=self._get_current_actor_name(),
                        document_date=payload.get("document_date", ""),
                        note=payload.get("note", ""),
                    )
                    self._send_json(HTTPStatus.CREATED, {**result, "summary": store.get_summary()})
                    return

                if route == "/api/purchases/received-item-expiry":
                    result = store.update_received_purchase_item_expiry(
                        payload.get("purchase_id", ""),
                        payload.get("purchase_item_id", ""),
                        expiry_input_mode=payload.get("expiry_input_mode", "direct"),
                        manufacture_date=payload.get("manufacture_date"),
                        expiry_date=payload.get("expiry_date"),
                        expected_updated_at=payload.get("expected_updated_at", ""),
                        actor=self._get_current_username() or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã cập nhật hạn dùng của dòng nhập hàng.",
                            "purchase": result["purchase"],
                            "item": result["item"],
                            "purchases": result["purchases"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/purchases/repair":
                    result = store.repair_purchase_document(
                        payload.get("purchase_id", ""),
                        action=payload.get("action", ""),
                        actor=self._get_current_username() or "",
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": result["message"],
                            "purchases": result["purchases"],
                            "detached_receipt_codes": result["detached_receipt_codes"],
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/adjustments/inventory":
                    if not self._require_inventory_adjust_permission():
                        return
                    receipt = store.create_inventory_adjustment_receipt(
                        items=payload.get("items", []),
                        reason=payload.get("reason", ""),
                        note=payload.get("note", ""),
                        actor=self._get_current_username() or "",
                        document_date=payload.get("document_date", ""),
                        adjustment_type=payload.get("adjustment_type", "inventory_adjustment"),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã tạo phiếu điều chỉnh tồn.",
                            "receipt": receipt,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/returns/customers":
                    receipt = store.create_customer_return_receipt(
                        customer_name=payload.get("customer_name", ""),
                        items=payload.get("items", []),
                        note=payload.get("note", ""),
                        source_type=payload.get("source_type", ""),
                        source_code=payload.get("source_code", ""),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã tạo phiếu trả hàng khách.",
                            "receipt": receipt,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                if route == "/api/returns/suppliers":
                    receipt = store.create_supplier_return_receipt(
                        supplier_name=payload.get("supplier_name", ""),
                        items=payload.get("items", []),
                        note=payload.get("note", ""),
                        source_type=payload.get("source_type", ""),
                        source_code=payload.get("source_code", ""),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.CREATED,
                        {
                            "message": "Đã tạo phiếu trả nhà cung cấp.",
                            "receipt": receipt,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                match = re.fullmatch(r"/(?:api/admin/products|api/products)/(\d+)/change-base-unit", route)
                if match:
                    if not self._require_admin():
                        return
                    product = store.change_product_base_unit(
                        product_id=match.group(1),
                        new_unit=payload.get("new_unit"),
                        conversion_rate=payload.get("conversion_rate"),
                        add_old_unit_to_conversions=bool(payload.get("add_old_unit_to_conversions", True)),
                        default_purchase_unit=payload.get("default_purchase_unit"),
                        default_sale_unit=payload.get("default_sale_unit"),
                        actor=payload.get("actor") or self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": f"Đã chuyển đổi đơn vị chính thành công sang '{product.get('unit')}'.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy API."})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

        def do_PUT(self) -> None:
            log_info(f"PUT {self.path}")
            try:
                self._do_PUT_internal()
            except Exception as e:
                log_error(f"Error in do_PUT for {self.path}: {e}", exc_info=True)
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Lỗi hệ thống nội bộ."})

        def _do_PUT_internal(self) -> None:
            route = self._normalize_route_path(self.path)
            if self._is_login_enabled() and not self._require_authenticated_session():
                return
            if route == "/api/state":
                try:
                    payload = self._read_json_body()
                    payload["actor"] = payload.get("actor") or self._get_current_actor_name()
                    self._log_sync_debug("PUT /api/state received", payload)
                    sync_state = store.save_sync_state(
                        payload,
                        actor_username=self._get_current_username() or "",
                        actor_role=self._get_current_role(),
                    )
                    self._log_sync_debug("PUT /api/state saved", payload)
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã lưu dữ liệu đồng bộ.",
                            "app": self._get_app_info(),
                            "debug": self._get_debug_info(),
                            "pagination": self._get_pagination_info(),
                            "runtime_version": store.get_runtime_version(),
                            **sync_state,
                        },
                    )
                except SyncConflictError as exc:
                    self._log_sync_debug(f"PUT /api/state conflict: {exc}", payload if 'payload' in locals() else None)
                    self._send_json(
                        HTTPStatus.CONFLICT,
                        {
                            "error": str(exc),
                            "conflict": {
                                "state_key": exc.state_key,
                                "expected_updated_at": exc.expected_updated_at,
                                "actual_updated_at": exc.actual_updated_at,
                            },
                        },
                    )
                except ValueError as exc:
                    self._log_sync_debug(f"PUT /api/state bad-request: {exc}", payload if 'payload' in locals() else None)
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            product_match = re.fullmatch(r"/api/products/(\d+)$", route)
            if product_match:
                try:
                    payload = self._read_json_body()
                    product = store.update_product(
                        product_id=product_match.group(1),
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
                        # Preserve an explicit false value so a product can be hidden from the public catalog.
                        is_public=payload.get("is_public"),
                        actor=payload.get("actor") or self._get_current_actor_name(),
                        unit_conversions=payload.get("unit_conversions"),
                        default_purchase_unit=payload.get("default_purchase_unit"),
                        default_sale_unit=payload.get("default_sale_unit"),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã cập nhật sản phẩm.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            match = re.fullmatch(r"/api/products/(\d+)/price", route)
            if match:
                try:
                    payload = self._read_json_body()
                    product = store.update_product_price(
                        match.group(1),
                        payload.get("price", 0),
                        actor=payload.get("actor") or self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã cập nhật giá nhập.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            match = re.fullmatch(r"/api/products/(\d+)/sale-price", route)
            if match:
                try:
                    payload = self._read_json_body()
                    product = store.update_product_sale_price(
                        match.group(1),
                        payload.get("sale_price", 0),
                        actor=payload.get("actor") or self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã cập nhật giá bán.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            match = re.fullmatch(r"/(?:api/admin/products|api/products)/(\d+)/change-base-unit", route)
            if match:
                if not self._require_admin():
                    return
                try:
                    payload = self._read_json_body()
                    product = store.change_product_base_unit(
                        product_id=match.group(1),
                        new_unit=payload.get("new_unit"),
                        conversion_rate=payload.get("conversion_rate"),
                        add_old_unit_to_conversions=bool(payload.get("add_old_unit_to_conversions", True)),
                        default_purchase_unit=payload.get("default_purchase_unit"),
                        default_sale_unit=payload.get("default_sale_unit"),
                        actor=payload.get("actor") or self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": f"Đã chuyển đổi đơn vị chính thành công sang '{product.get('unit')}'.",
                            "product": product,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            cust_match = re.fullmatch(r"/api/customers/([^/]+)$", route)
            if cust_match:
                try:
                    payload = self._read_json_body()
                    result = store.update_customer(
                        cust_match.group(1),
                        name=payload.get("name"),
                        phone=payload.get("phone"),
                        address=payload.get("address"),
                        zalo_url=payload.get("zalo_url") if "zalo_url" in payload else payload.get("zaloUrl"),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(HTTPStatus.OK, result)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy API."})

        def do_DELETE(self) -> None:
            log_info(f"DELETE {self.path}")
            try:
                self._do_DELETE_internal()
            except Exception as e:
                log_error(f"Error in do_DELETE for {self.path}: {e}", exc_info=True)
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Lỗi hệ thống nội bộ."})

        def _do_DELETE_internal(self) -> None:
            route = self._normalize_route_path(self.path)

            match_zg = re.fullmatch(r"/api/admin/zalo-groups/([^/]+)", route)
            if match_zg:
                try:
                    store.delete_zalo_group(match_zg.group(1))
                    self._send_json(HTTPStatus.OK, {"message": "Đã xóa nhóm Zalo."})
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            route = self._normalize_route_path(self.path)
            if self._is_login_enabled() and not self._require_authenticated_session():
                return
            if route.startswith("/api/admin/"):
                if not self._require_admin():
                    return
                
                match = re.fullmatch(r"/api/admin/products/(\d+)/hard", route)
                if match:
                    try:
                        deleted = store.hard_delete_product(match.group(1), actor=self._get_current_actor_name())
                        self._send_json(HTTPStatus.OK, deleted)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                match = re.fullmatch(r"/api/admin/customers/([^/]+)/hard", route)
                if match:
                    try:
                        deleted = store.hard_delete_customer(match.group(1), actor=self._get_current_actor_name())
                        self._send_json(HTTPStatus.OK, deleted)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return

                match = re.fullmatch(r"/api/admin/suppliers/([^/]+)/hard", route)
                if match:
                    try:
                        deleted = store.hard_delete_supplier(match.group(1), actor=self._get_current_actor_name())
                        self._send_json(HTTPStatus.OK, deleted)
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy API admin."})
                return

            match = re.fullmatch(r"/api/products/(\d+)$", route)
            if match:
                try:
                    deleted = store.delete_product(
                        match.group(1),
                        actor=self._get_current_actor_name(),
                    )
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "message": "Đã chuyển sản phẩm sang danh mục đã xóa.",
                            "deleted": deleted,
                            "summary": store.get_summary(),
                        },
                    )
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            exp_match = re.fullmatch(r"/api/expenses/([^/]+)$", route)
            if exp_match:
                try:
                    result = store.delete_operating_expense(exp_match.group(1), actor=self._get_current_actor_name())
                    self._send_json(HTTPStatus.OK, result)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy API."})

        def log_message(self, format_string: str, *args) -> None:
            return

        def _read_binary_body(self) -> bytes:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0:
                raise ValueError("Thiếu dữ liệu gửi lên.")
            return self.rfile.read(content_length)

        def _read_json_body(self) -> dict:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0:
                raise ValueError("Thiếu dữ liệu gửi lên.")

            raw_body = self.rfile.read(content_length).decode("utf-8")
            try:
                return json.loads(raw_body)
            except json.JSONDecodeError as exc:
                raise ValueError("Dữ liệu JSON không hợp lệ.") from exc

        @staticmethod
        def _master_csv_columns(entity_type: str) -> list[str]:
            if entity_type == "products":
                return [
                    "id",
                    "global_id",
                    "name",
                    "category",
                    "unit",
                    "price",
                    "sale_price",
                    "low_stock_threshold",
                    "shelf_life_days",
                    "storage_life_days",
                    "images",
                    "details",
                    "recipe",
                    "note",
                    "is_public",
                    "is_deleted",
                    "deleted_at",
                    "created_at",
                    "updated_at",
                ]
            if entity_type == "customers":
                return [
                    "id",
                    "name",
                    "phone",
                    "address",
                    "zaloUrl",
                    "createdAt",
                    "updatedAt",
                    "deletedAt",
                ]
            if entity_type == "suppliers":
                return [
                    "id",
                    "name",
                    "phone",
                    "address",
                    "note",
                    "createdAt",
                    "updatedAt",
                    "deletedAt",
                ]
            raise ValueError("Loại dữ liệu master không hợp lệ.")

        @classmethod
        def _build_master_csv_bytes(cls, entity_type: str, records: list[dict]) -> bytes:
            output = io.StringIO()
            columns = cls._master_csv_columns(entity_type)
            writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            for record in records:
                row = {}
                for key in columns:
                    val = record.get(key)
                    if val is None:
                        row[key] = ""
                    elif key == "images" and isinstance(val, list):
                        row[key] = json.dumps(val, ensure_ascii=False)
                    else:
                        row[key] = str(val)
                writer.writerow(row)
            return output.getvalue().encode("utf-8-sig")

        @staticmethod
        def _parse_csv_float(value: str, field_name: str, default: float | None = None) -> float | None:
            cleaned = str(value or "").strip()
            if not cleaned:
                return default
            try:
                return float(cleaned)
            except ValueError as exc:
                raise ValueError(f"Giá trị số không hợp lệ ở cột '{field_name}': {cleaned}") from exc

        @classmethod
        def _parse_master_csv_records(cls, entity_type: str, raw_csv: str) -> list[dict]:
            raw_text = str(raw_csv or "").lstrip("\ufeff").strip()
            if not raw_text:
                raise ValueError("File CSV import đang trống.")

            try:
                reader = csv.DictReader(io.StringIO(raw_text))
            except csv.Error as exc:
                raise ValueError("Không đọc được định dạng CSV.") from exc

            if not reader.fieldnames:
                raise ValueError("File CSV thiếu dòng tiêu đề (header).")
            normalized_headers = {str(field or "").strip() for field in reader.fieldnames if field}
            required_headers = set(cls._master_csv_columns(entity_type))
            if entity_type == "products":
                required_headers = {
                    "name",
                    "category",
                    "unit",
                    "price",
                    "sale_price",
                    "low_stock_threshold",
                }
            elif entity_type == "customers":
                required_headers = {"name", "phone"}
            elif entity_type == "suppliers":
                required_headers = {"name", "phone"}
            missing_headers = sorted(required_headers - normalized_headers)
            if missing_headers:
                raise ValueError(
                    "File CSV không đúng mẫu cho dữ liệu "
                    f"{entity_type}. Thiếu cột: {', '.join(missing_headers)}."
                )

            records: list[dict] = []
            for row in reader:
                data = {str(key or "").strip(): str(value or "").strip() for key, value in row.items() if key}
                if not any(data.values()):
                    continue
                if entity_type == "products":
                    price = cls._parse_csv_float(data.get("price", ""), "price", 0)
                    threshold = cls._parse_csv_float(data.get("low_stock_threshold", ""), "low_stock_threshold", 5)
                    shelf_life_days = cls._parse_csv_float(data.get("shelf_life_days", ""), "shelf_life_days", None)
                    storage_life_days = cls._parse_csv_float(data.get("storage_life_days", ""), "storage_life_days", None)
                    records.append(
                        {
                            "id": data.get("id", ""),
                            "global_id": data.get("global_id", ""),
                            "name": data.get("name", ""),
                            "category": data.get("category", ""),
                            "unit": data.get("unit", ""),
                            "price": 0 if price is None else price,
                            "sale_price": cls._parse_csv_float(data.get("sale_price", ""), "sale_price", None),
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
                        }
                    )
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

        @staticmethod
        def _validate_import_entity_match(import_entity_type: str, payload: dict) -> None:
            source_entity_type = str(payload.get("entity_type") or "").strip().lower()
            if source_entity_type and source_entity_type != import_entity_type:
                raise ValueError(
                    "File import không đúng loại dữ liệu. "
                    f"Bạn đang import '{source_entity_type}' vào '{import_entity_type}'."
                )



        def _serve_static_file(self, relative_path: str, request_path: str | None = None, base_dir: Path | None = None) -> None:
            if base_dir is None:
                base_dir = STATIC_DIR
            safe_path = (base_dir / relative_path).resolve()
            static_root = base_dir.resolve()
            if not safe_path.is_file() or (static_root not in safe_path.parents and safe_path != static_root):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy file."})
                return

            content_type, _ = mimetypes.guess_type(safe_path.name)
            payload = safe_path.read_bytes()
            cache_control = short_lived_asset_cache
            parsed_request_path = urlparse(self.path)
            has_version_query = any(key == "v" and value for key, value in parse_qsl(parsed_request_path.query))
            if safe_path.suffix == ".html":
                html_text = payload.decode("utf-8")
                payload = js_asset_versions.inject_index_versions(html_text).encode("utf-8")
                content_type = "text/html; charset=utf-8"
                cache_control = revalidated_cache
            elif safe_path.suffix == ".js":
                source_text = payload.decode("utf-8")
                relative_js_path = safe_path.relative_to(static_root).as_posix()
                payload = js_asset_versions.rewrite_module_imports(relative_js_path, source_text).encode("utf-8")
                content_type = "application/javascript; charset=utf-8"
                cache_control = long_lived_asset_cache if has_version_query else revalidated_cache
            elif has_version_query:
                cache_control = long_lived_asset_cache
            etag = self._build_static_etag(payload)
            if self.headers.get("If-None-Match") == etag:
                self.send_response(HTTPStatus.NOT_MODIFIED)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", cache_control)
                self.end_headers()
                return
            response_payload = payload
            encoding = None
            if self._accepts_gzip() and self._should_gzip_static_response(safe_path, payload):
                response_payload = gzip.compress(payload, compresslevel=6)
                encoding = "gzip"
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type or "application/octet-stream")
            self.send_header("Cache-Control", cache_control)
            self.send_header("ETag", etag)
            if encoding:
                self.send_header("Content-Encoding", encoding)
                self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(response_payload)))
            self.end_headers()
            try:
                self.wfile.write(response_payload)
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                return

        @staticmethod
        def _build_static_etag(payload: bytes) -> str:
            return f'"{hashlib.sha256(payload).hexdigest()}"'

        def _accepts_gzip(self) -> bool:
            accepted_encodings = str(self.headers.get("Accept-Encoding") or "")
            return any(part.strip().split(";", 1)[0].lower() == "gzip" for part in accepted_encodings.split(","))

        @staticmethod
        def _should_gzip_static_response(file_path: Path, payload: bytes) -> bool:
            return file_path.suffix in {".css", ".html", ".js", ".json", ".svg", ".txt"} and len(payload) >= 1024

        @staticmethod
        def _is_login_enabled() -> bool:
            return auth_enabled

        def _should_touch_session(self) -> bool:
            return str(self.headers.get("X-Session-Activity") or "").strip().lower() != "passive"

        def _get_session_cookie_name(self) -> str:
            return build_port_scoped_cookie_name(
                ADMIN_SESSION_COOKIE,
                self.headers.get("Host"),
            )

        def _get_session_token(self) -> str | None:
            raw_cookie = self.headers.get("Cookie")
            cookies = parse_cookie_header(raw_cookie)
            for cookie_name in build_session_cookie_name_candidates(
                ADMIN_SESSION_COOKIE,
                self.headers.get("Host"),
            ):
                token = cookies.get(cookie_name)
                if token:
                    return token
            return None

        def _resolve_current_session(self, *, touch: bool | None = None) -> tuple[dict | None, bool]:
            token = self._get_session_token()
            return admin_sessions.resolve_session(
                token,
                touch=self._should_touch_session() if touch is None else touch,
            )

        def _get_current_session(self, *, touch: bool | None = None) -> dict | None:
            session, _ = self._resolve_current_session(touch=touch)
            return session

        def _get_current_username(self) -> str | None:
            session = self._get_current_session(touch=False)
            return str(session.get("username") or "") if session else None

        def _get_current_role(self) -> str:
            session = self._get_current_session(touch=False)
            return str(session.get("role") or "") if session else ""

        def _get_current_permissions(self) -> list[str]:
            session = self._get_current_session(touch=False)
            if not session:
                return []
            raw_permissions = session.get("permissions") or []
            if not isinstance(raw_permissions, list):
                return []
            return [
                str(permission or "").strip()
                for permission in raw_permissions
                if str(permission or "").strip()
            ]

        def _get_current_actor_name(self) -> str:
            return self._get_current_username() or "Nhân viên"

        def _has_procurement_manage_permission(self) -> bool:
            if self._get_current_role() == "admin":
                return True
            username = self._get_current_username() or ""
            manager_usernames = procurement_config.get("planner_manager_usernames", [])
            if isinstance(manager_usernames, list) and username in {str(entry or "").strip() for entry in manager_usernames}:
                return True
            return "procurement_batch_manage" in set(self._get_current_permissions())

        def _has_named_permission(self, permission_name: str) -> bool:
            clean_permission_name = str(permission_name or "").strip()
            if not clean_permission_name:
                return False
            if self._get_current_role() == "admin":
                return True
            return clean_permission_name in set(self._get_current_permissions())

        def _has_inventory_adjust_permission(self) -> bool:
            return self._has_named_permission("inventory_adjust_manage")

        def _has_document_cancel_approval_permission(self) -> bool:
            return self._has_named_permission("document_cancel_approve")

        def _require_named_permission(self, permission_name: str, error_message: str) -> bool:
            if not self._is_login_enabled():
                return True
            session, expired = self._resolve_current_session()
            if expired:
                self._send_json(
                    HTTPStatus.UNAUTHORIZED,
                    self._build_auth_required_payload(session_expired=True),
                )
                return False
            if not session:
                self._send_json(HTTPStatus.UNAUTHORIZED, self._build_auth_required_payload())
                return False
            if self._has_named_permission(permission_name):
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {"error": error_message},
            )
            return False

        def _require_inventory_adjust_permission(self) -> bool:
            session, expired = self._resolve_current_session()
            if expired:
                self._send_json(
                    HTTPStatus.UNAUTHORIZED,
                    self._build_auth_required_payload(session_expired=True),
                )
                return False
            if not session:
                self._send_json(
                    HTTPStatus.UNAUTHORIZED,
                    {"error": "Cần đăng nhập tài khoản có quyền điều chỉnh tồn."},
                )
                return False
            if self._has_inventory_adjust_permission():
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {"error": "Tài khoản này không có quyền điều chỉnh tồn trực tiếp."},
            )
            return False

        def _require_document_cancel_approval_permission(self) -> bool:
            if not self._is_login_enabled():
                self._send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Cần bật EnableLogin để dùng luồng hủy có phê duyệt."},
                )
                return False
            session, expired = self._resolve_current_session()
            if expired:
                self._send_json(
                    HTTPStatus.UNAUTHORIZED,
                    self._build_auth_required_payload(session_expired=True),
                )
                return False
            if not session:
                self._send_json(HTTPStatus.UNAUTHORIZED, self._build_auth_required_payload())
                return False
            if self._has_document_cancel_approval_permission():
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {"error": "Tài khoản này không có quyền duyệt yêu cầu hủy chứng từ."},
            )
            return False

        @staticmethod
        def _build_document_cancel_type_label(document_type: str) -> str:
            return "đơn xuất" if str(document_type or "").strip() == "order" else "phiếu nhập"

        def _send_document_cancel_request_notification(self, request_doc: dict) -> dict:
            subject = (
                f"Yêu cầu hủy {self._build_document_cancel_type_label(request_doc.get('document_type') or '')} "
                f"{request_doc.get('document_code') or request_doc.get('document_id') or ''}"
            ).strip()
            body = "\n".join(
                [
                    "Có yêu cầu hủy chứng từ mới cần phê duyệt.",
                    f"Request: {request_doc.get('request_code') or request_doc.get('request_id') or ''}",
                    f"Loại chứng từ: {self._build_document_cancel_type_label(request_doc.get('document_type') or '')}",
                    f"Mã chứng từ: {request_doc.get('document_code') or request_doc.get('document_id') or ''}",
                    f"Người yêu cầu: {request_doc.get('requested_by') or ''}",
                    f"Lý do: {request_doc.get('cancel_reason') or ''}",
                    f"Thời gian: {request_doc.get('created_at') or ''}",
                    "Mở màn Xuất hàng hoặc Nhập hàng trong app để duyệt/từ chối yêu cầu.",
                ]
            )
            try:
                return send_mail_notification(
                    mail_config=mail_config,
                    subject=subject,
                    body=body,
                )
            except Exception as exc:
                return {
                    "sent": False,
                    "skipped": False,
                    "reason": str(exc),
                }

        def _get_procurement_permission_payload(self) -> dict:
            return {
                "can_manage_batch": self._has_procurement_manage_permission(),
                "is_lock_owner": self._is_current_procurement_lock_owner(),
            }

        def _build_procurement_status_payload(self, status_override: dict | None = None) -> dict:
            status = status_override or store.get_procurement_status(
                lock_timeout_minutes=self._get_procurement_lock_timeout_minutes(),
            )
            return {
                **status,
                "config": self._get_procurement_public_config(),
                "permissions": self._get_procurement_permission_payload(),
            }

        def _is_current_procurement_lock_owner(self) -> bool:
            username = self._get_current_username() or ""
            if not username:
                return False
            status = store.get_procurement_status(
                lock_timeout_minutes=self._get_procurement_lock_timeout_minutes(),
            )
            lock = status.get("lock") or {}
            return str(lock.get("owner_username") or "") == username

        def _get_session_status_payload(self, session_token: str | None = None) -> dict:
            token = session_token if session_token is not None else self._get_session_token()
            session = admin_sessions.get_session(token, touch=False)
            username = str(session.get("username") or "") if session else ""
            role = str(session.get("role") or "") if session else ""
            
            configured_admin_path = str((system_config or {}).get("admin_path", "/admin")).lower()
            if not configured_admin_path.startswith("/"):
                configured_admin_path = "/" + configured_admin_path

            session_permissions = [
                str(permission or "").strip()
                for permission in ((session or {}).get("permissions") or [])
                if str(permission or "").strip()
            ]
            ai_cfg = (system_config or {}).get("ai") or {}
            ai_enabled_for_session = bool(session) and user_can_use_ai_assistant(
                ai_config=ai_cfg,
                role=role,
                permissions=session_permissions,
            )
            ai_allow_own = bool(ai_cfg.get("allow_user_own_gemini_key", False))
            user_cred_status = "none"
            if session and username and ai_allow_own and hasattr(store, "get_ai_user_credential"):
                cred = store.get_ai_user_credential(username, include_secret=False)
                if cred:
                    user_cred_status = str(cred.get("status") or "none")

            return {
                "authenticated": bool(session),
                "username": username,
                "role": role,
                "admin_path": configured_admin_path,
                "permissions": session_permissions,
                "is_admin": role == "admin",
                "ai_assistant_enabled": ai_enabled_for_session,
                "ai_allow_user_own_key": ai_allow_own,
                "ai_user_credential_status": user_cred_status,
                "enable_login": auth_enabled,
                "enable_admin_locked_edit": bool((system_config or {}).get("EnableAdminLockedEdit", False)),
                "session_started_at": str(session.get("started_at") or "") if session else "",
                "timeout_minutes": admin_session_timeout_minutes if role == "admin" else session_timeout_minutes,
                "app": self._get_app_info(),
                "debug": self._get_debug_info(),
                "pagination": self._get_pagination_info(),
            }

        @staticmethod
        def _build_auth_required_payload(*, session_expired: bool = False, admin_only: bool = False) -> dict:
            if session_expired:
                return {
                    "error": "Phiên đăng nhập đã hết hạn.",
                    "session_expired": True,
                }
            if admin_only:
                return {"error": "Cần đăng nhập Master Admin."}
            return {"error": "Cần đăng nhập hệ thống."}

        def _require_authenticated_session(self) -> bool:
            session, expired = self._resolve_current_session()
            if session:
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                self._build_auth_required_payload(session_expired=expired),
            )
            return False

        def _require_admin(self) -> bool:
            session, expired = self._resolve_current_session()
            if expired:
                self._send_json(
                    HTTPStatus.UNAUTHORIZED,
                    self._build_auth_required_payload(session_expired=True),
                )
                return False
            if session and str(session.get("role") or "") == "admin":
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                self._build_auth_required_payload(admin_only=True),
            )
            return False

        def _require_procurement_manager(self) -> bool:
            if self._procurement_requires_login() and self._is_login_enabled():
                session, expired = self._resolve_current_session()
                if expired:
                    self._send_json(
                        HTTPStatus.UNAUTHORIZED,
                        self._build_auth_required_payload(session_expired=True),
                    )
                    return False
                if not session:
                    self._send_json(HTTPStatus.UNAUTHORIZED, self._build_auth_required_payload())
                    return False
            if self._procurement_requires_login() and not self._is_login_enabled():
                self._send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Batch mode cần bật EnableLogin để xác định người giữ khóa."},
                )
                return False
            if self._has_procurement_manage_permission():
                return True
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {"error": "Tài khoản này không có quyền xử lý kỳ gom nhập."},
            )
            return False

        def _build_cookie_header(self, cookie_name: str, cookie_value: str, *, max_age: int | None = None) -> str:
            header = f"{cookie_name}={cookie_value}; Path=/; HttpOnly; SameSite=Lax"
            if max_age is not None:
                header += f"; Max-Age={max_age}"
            return header

        def _build_session_cookie_headers(self, token: str, role: str | None = None) -> list[tuple[str, str]]:
            cookie_name = self._get_session_cookie_name()
            max_age = None
            if role is not None:
                # Đảm bảo Max-Age được set cho cookie dựa trên timeout config để tránh việc 
                # trình duyệt (đặc biệt trên mobile) xóa cookie ngay khi đóng tab (Session Cookie)
                max_age = (admin_session_timeout_minutes if role == "admin" else session_timeout_minutes) * 60
            headers = [("Set-Cookie", self._build_cookie_header(cookie_name, token, max_age=max_age))]
            if cookie_name != ADMIN_SESSION_COOKIE:
                headers.append(("Set-Cookie", self._build_cookie_header(ADMIN_SESSION_COOKIE, "", max_age=0)))
            return headers

        def _build_logout_cookie_headers(self) -> list[tuple[str, str]]:
            headers: list[tuple[str, str]] = []
            for cookie_name in build_session_cookie_name_candidates(
                ADMIN_SESSION_COOKIE,
                self.headers.get("Host"),
            ):
                headers.append(("Set-Cookie", self._build_cookie_header(cookie_name, "", max_age=0)))
            return headers

        def _send_binary(
            self,
            status: HTTPStatus,
            payload: bytes,
            *,
            content_type: str,
            download_name: str | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            if download_name:
                self.send_header("Content-Disposition", f'attachment; filename="{download_name}"')
            self.end_headers()
            self.wfile.write(payload)

        def _send_binary_file(self, file_path: Path, *, content_type: str, download_name: str | None = None) -> None:
            self._send_binary(
                HTTPStatus.OK,
                file_path.read_bytes(),
                content_type=content_type,
                download_name=download_name,
            )

        def _send_json(self, status: HTTPStatus, payload: dict, extra_headers: list[tuple[str, str]] | None = None) -> None:
            try:
                data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            except Exception as json_exc:
                log_error(f"JSON serialization error: {json_exc}. Payload: {payload}", exc_info=True)
                data = json.dumps({"error": "Internal server error during JSON serialization."}).encode("utf-8")
                status = HTTPStatus.INTERNAL_SERVER_ERROR
            
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            
            has_set_cookie = any(key.lower() == "set-cookie" for key, _ in extra_headers) if extra_headers else False
            
            if self._is_login_enabled() and status not in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN) and not has_set_cookie:
                session = self._get_current_session(touch=False)
                if session:
                    token = self._get_session_token()
                    if token:
                        for key, value in self._build_session_cookie_headers(token, session.get("role")):
                            self.send_header(key, value)
                            
            for key, value in extra_headers or []:
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(data)

    return InventoryRequestHandler

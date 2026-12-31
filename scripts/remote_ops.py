#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/remote_ops.py
Môi trường trung gian kết nối và thực thi headless operations lên Debian server.
#Issue183: Thiết lập cầu nối vận hành trung gian (Intermediate Bridge) giữa Agent/Portal và Debian Server.
"""

from __future__ import annotations

import argparse
import http.cookiejar
import json
import os
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

# Đường dẫn config mặc định
ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "data" / "system_config.json"


def _strip_accents(text: str) -> str:
    """Loại bỏ dấu tiếng Việt để tìm kiếm mờ không dấu."""
    if not text:
        return ""
    normalized = unicodedata.normalize("NFD", text)
    return "".join(c for c in normalized if unicodedata.category(c) != "Mn").lower()


def load_default_credentials(target_env: str = "") -> tuple[str, str, str]:
    """Lấy cấu hình URL và thông tin đăng nhập mặc định. Mặc định ưu tiên Staging; chỉ dùng PROD_* khi chỉ định prod."""
    env_mode = (target_env or os.environ.get("REMOTE_ENV", "staging")).strip().lower()
    if os.environ.get("REMOTE_APP_URL") and not target_env:
        default_url = os.environ["REMOTE_APP_URL"]
        default_user = os.environ.get("REMOTE_ADMIN_USER", "")
        default_pass = os.environ.get("REMOTE_ADMIN_PASSWORD", "")
    elif env_mode in ("prod", "production"):
        default_url = os.environ.get("PROD_APP_URL", os.environ.get("REMOTE_APP_URL", ""))
        default_user = os.environ.get("PROD_ADMIN_USER", os.environ.get("REMOTE_ADMIN_USER", ""))
        default_pass = os.environ.get("PROD_ADMIN_PASSWORD", os.environ.get("REMOTE_ADMIN_PASSWORD", ""))
    else:
        default_url = os.environ.get("STAGING_APP_URL", "https://qts-home.duckdns.org/qltp/")
        default_user = os.environ.get("STAGING_ADMIN_USER", "")
        default_pass = os.environ.get("STAGING_ADMIN_PASSWORD", "")

    if (not default_user or not default_pass) and CONFIG_PATH.is_file():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                admin_cfg = cfg.get("admin", {})
                if not default_user:
                    default_user = admin_cfg.get("username", "masteradmin")
                if not default_pass:
                    default_pass = admin_cfg.get("password", "admin12345")
        except Exception:
            pass

    return default_url, default_user or "masteradmin", default_pass or "admin12345"


class RemoteStoreClient:
    """Client giao tiếp headless API với máy chủ Debian Quản lý Thực phẩm Chay."""

    def __init__(
        self,
        base_url: str | None = None,
        username: str | None = None,
        password: str | None = None,
        insecure_ssl: bool = True,
        target_env: str = "",
    ):
        def_url, def_user, def_pass = load_default_credentials(target_env=target_env)
        self.base_url = (base_url or def_url).rstrip("/") + "/"
        self.username = username or def_user
        self.password = password or def_pass
        self.insecure_ssl = insecure_ssl
        self.admin_path = "/qlht"
        self.is_authenticated = False
        self.session_data: dict[str, Any] = {}

        # Cấu hình cookie jar và SSL context
        self.cookie_jar = http.cookiejar.CookieJar()
        self.ssl_context = ssl.create_default_context()
        if self.insecure_ssl:
            self.ssl_context.check_hostname = False
            self.ssl_context.verify_mode = ssl.CERT_NONE

        cookie_handler = urllib.request.HTTPCookieProcessor(self.cookie_jar)
        https_handler = urllib.request.HTTPSHandler(context=self.ssl_context)
        self.opener = urllib.request.build_opener(cookie_handler, https_handler)

    def _build_url(self, endpoint: str) -> str:
        endpoint = endpoint.lstrip("/")
        return urllib.parse.urljoin(self.base_url, endpoint)

    def _request(
        self,
        method: str,
        endpoint: str,
        payload: dict[str, Any] | list[Any] | None = None,
        headers: dict[str, str] | None = None,
        raw_data: bytes | None = None,
    ) -> dict[str, Any]:
        url = self._build_url(endpoint)
        req_headers = {"User-Agent": "RemoteStoreClient/1.0", "Accept": "application/json"}
        if headers:
            req_headers.update(headers)

        data = None
        if raw_data is not None:
            data = raw_data
        elif payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            req_headers["Content-Type"] = "application/json; charset=utf-8"

        request = urllib.request.Request(url, data=data, headers=req_headers, method=method.upper())

        try:
            with self.opener.open(request, timeout=20) as resp:
                body = resp.read().decode("utf-8")
                if not body.strip():
                    return {}
                return json.loads(body)
        except urllib.error.HTTPError as error:
            error_body = error.read().decode("utf-8", errors="replace")
            try:
                err_json = json.loads(error_body)
                msg = err_json.get("error") or err_json.get("message") or error_body
            except Exception:
                msg = error_body
            raise RuntimeError(f"HTTP {error.code} khi gọi {url}: {msg}") from error
        except Exception as error:
            raise RuntimeError(f"Lỗi kết nối tới {url}: {error}") from error

    def get_status(self) -> dict[str, Any]:
        """Lấy trạng thái cấu hình hệ thống từ máy chủ từ xa."""
        res = self._request("GET", "api/session/status")
        if "admin_path" in res:
            self.admin_path = res["admin_path"]
        return res

    def login(self) -> dict[str, Any]:
        """Thực hiện đăng nhập Master Admin để lấy session cookie."""
        self.get_status()
        payload = {"username": self.username, "password": self.password}
        res = self._request("POST", "api/admin/login", payload=payload)
        self.is_authenticated = bool(res.get("authenticated", False))
        self.session_data = res
        return res

    def ensure_authenticated(self) -> None:
        if not self.is_authenticated:
            self.login()

    def get_products(self) -> list[dict[str, Any]]:
        """Lấy danh sách tất cả sản phẩm đang có trên server."""
        self.ensure_authenticated()
        res = self._request("GET", "api/products")
        if isinstance(res, dict) and "products" in res:
            return res["products"]
        if isinstance(res, list):
            return res
        return []

    def get_summary(self) -> dict[str, Any]:
        """Lấy thông tin tóm tắt tồn kho và sản phẩm."""
        self.ensure_authenticated()
        res = self._request("GET", "api/products")
        return res.get("summary", {}) if isinstance(res, dict) else {}

    def get_suppliers(self) -> list[dict[str, Any]]:
        """Lấy danh sách các nhà cung cấp đang hoạt động trên hệ thống."""
        self.ensure_authenticated()
        state = self._request("GET", "api/state")
        raw_suppliers = state.get("suppliers", []) if isinstance(state, dict) else []
        return [
            s for s in raw_suppliers
            if not s.get("deleted_at") and not s.get("deletedAt")
        ]

    def resolve_supplier(self, query: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
        """
        Tìm nhà cung cấp theo ID hoặc tên:
        - Nếu khớp chính xác ID hoặc tên: trả về (supplier, [])
        - Nếu tìm thấy nhiều kết quả gần đúng: trả về (None, matches)
        - Nếu không tìm thấy: trả về (None, [])
        """
        suppliers = self.get_suppliers()
        q = query.strip().lower()
        if not q:
            return None, suppliers

        # 1. Khớp chính xác ID
        for s in suppliers:
            if s.get("id") == query.strip():
                return s, []

        # 2. Khớp chính xác Tên (không phân biệt hoa thường)
        for s in suppliers:
            if s.get("name", "").strip().lower() == q:
                return s, []

        # 3. Khớp một phần có dấu (partial / contains có dấu)
        matches = [
            s for s in suppliers
            if q in s.get("name", "").lower() or q in s.get("phone", "").lower() or q in s.get("address", "").lower()
        ]
        if len(matches) == 1:
            return matches[0], []
        if len(matches) > 1:
            return None, matches

        # 4. Tìm kiếm mờ không phân biệt dấu và tìm theo từng từ (Fuzzy matching)
        q_no_acc = _strip_accents(query)
        fuzzy_matches = []
        for s in suppliers:
            s_name_no = _strip_accents(s.get("name", ""))
            s_addr_no = _strip_accents(s.get("address", ""))
            s_phone = s.get("phone", "")
            if q_no_acc in s_name_no or q_no_acc in s_addr_no or q_no_acc in s_phone:
                fuzzy_matches.append(s)
                continue
            # Token search: tất cả các từ trong query có mặt trong tên/địa chỉ
            tokens = [t for t in q_no_acc.split() if len(t) > 1]
            if tokens and all(t in s_name_no or t in s_addr_no for t in tokens):
                fuzzy_matches.append(s)

        if len(fuzzy_matches) == 1:
            return fuzzy_matches[0], []
        return None, fuzzy_matches

    def preview_scrutiny_products(
        self, new_records: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """
        Cơ chế Tiếp nhận & Xét kỹ (Intake & Scrutiny):
        Đối chiếu danh sách sản phẩm mới/cập nhật với dữ liệu trên live server.
        Trả về phân tích: món mới, món cập nhật, thay đổi giá, cảnh báo rủi ro.
        """
        existing_products = self.get_products()
        by_name = {p["name"].strip().lower(): p for p in existing_products}
        by_id = {str(p.get("id")): p for p in existing_products}
        by_global_id = {str(p.get("global_id")): p for p in existing_products if p.get("global_id")}

        created_items = []
        updated_items = []
        warnings = []

        for idx, rec in enumerate(new_records, start=1):
            name = str(rec.get("name") or "").strip()
            if not name:
                warnings.append(f"Mục #{idx}: Thiếu tên sản phẩm.")
                continue

            # Tìm đối tượng tương ứng trên server
            match = None
            if rec.get("global_id") and str(rec["global_id"]) in by_global_id:
                match = by_global_id[str(rec["global_id"])]
            elif rec.get("id") and str(rec["id"]) in by_id:
                match = by_id[str(rec["id"])]
            elif name.lower() in by_name:
                match = by_name[name.lower()]

            price = float(rec.get("price") or 0)
            sale_price = float(rec.get("sale_price") or 0)
            stock = float(rec.get("stock") or 0)
            unit = str(rec.get("unit") or "cái").strip()

            # Kiểm tra logic nghiệp vụ
            if price > 0 and sale_price > 0 and sale_price < price:
                warnings.append(f"[{name}] Giá bán ({sale_price:,.0f}đ) thấp hơn giá nhập ({price:,.0f}đ)!")

            if match:
                old_price = float(match.get("price") or 0)
                old_sale = float(match.get("sale_price") or 0)
                old_stock = float(match.get("stock") or 0)

                # Cảnh báo biến động giá lớn (> 30%)
                if old_price > 0 and price > 0:
                    diff_pct = abs(price - old_price) / old_price * 100
                    if diff_pct >= 30:
                        warnings.append(
                            f"[{name}] Giá nhập thay đổi mạnh: {old_price:,.0f}đ -> {price:,.0f}đ ({diff_pct:.1f}%)"
                        )
                if old_sale > 0 and sale_price > 0:
                    diff_pct = abs(sale_price - old_sale) / old_sale * 100
                    if diff_pct >= 30:
                        warnings.append(
                            f"[{name}] Giá bán thay đổi mạnh: {old_sale:,.0f}đ -> {sale_price:,.0f}đ ({diff_pct:.1f}%)"
                        )

                updated_items.append({
                    "id": match.get("id"),
                    "global_id": match.get("global_id"),
                    "name": name,
                    "unit": unit,
                    "old_price": old_price,
                    "new_price": price or old_price,
                    "old_sale_price": old_sale,
                    "new_sale_price": sale_price or old_sale,
                    "current_stock": old_stock,
                    "suggested_stock": stock if "stock" in rec else old_stock,
                    "category": rec.get("category") or match.get("category") or "Khác",
                })
            else:
                created_items.append({
                    "name": name,
                    "unit": unit,
                    "price": price,
                    "sale_price": sale_price,
                    "stock": stock,
                    "category": rec.get("category") or "Khác",
                    "secondary_unit": rec.get("secondary_unit"),
                    "conversion_factor": rec.get("conversion_factor"),
                })

        return {
            "total_input": len(new_records),
            "new_count": len(created_items),
            "update_count": len(updated_items),
            "new_items": created_items,
            "updated_items": updated_items,
            "warnings": warnings,
        }

    def push_products_batch(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        """Gọi API /api/admin/import/products để cập nhật hoặc tạo mới hàng loạt."""
        self.ensure_authenticated()
        payload = {
            "entity_type": "products",
            "records": records,
        }
        res = self._request("POST", "api/admin/import/products", payload=payload)
        return res

    def push_inventory_adjustment(
        self, items: list[dict[str, Any]], reason: str = "Kiểm kê định kỳ từ Agent Portal"
    ) -> dict[str, Any]:
        """
        Gửi điều chỉnh tồn kho trực tiếp qua POST /api/adjustments/inventory.
        Mỗi item: {"product_id": int, "adjusted_quantity": float, "system_quantity": float}
        """
        self.ensure_authenticated()
        payload = {
            "reason": reason,
            "items": items,
        }
        return self._request("POST", "api/adjustments/inventory", payload=payload)

    def upload_image(self, file_path_or_url: str | Path) -> str:
        """Tải ảnh lên máy chủ qua POST /api/products/images/upload và trả về image URL."""
        self.ensure_authenticated()
        s_target = str(file_path_or_url).strip()
        filename = "image.jpg"

        if s_target.startswith("http://") or s_target.startswith("https://"):
            req = urllib.request.Request(s_target, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, context=self.ssl_context) as resp:
                data = resp.read()
            filename = s_target.split("/")[-1].split("?")[0] or "image.jpg"
        else:
            p = Path(s_target)
            if not p.is_file():
                raise FileNotFoundError(f"Không tìm thấy file ảnh: {s_target}")
            data = p.read_bytes()
            filename = p.name

        res = self._request(
            "POST",
            f"api/products/images/upload?filename={urllib.parse.quote(filename)}",
            headers={"Content-Type": "application/octet-stream"},
            raw_data=data,
        )
        return res.get("url", "")

    def create_product(self, product_data: dict[str, Any]) -> dict[str, Any]:
        """Tạo sản phẩm mới qua POST /api/products."""
        self.ensure_authenticated()
        return self._request("POST", "api/products", payload=product_data)

    def update_product(self, product_id: int, product_data: dict[str, Any]) -> dict[str, Any]:
        """Cập nhật sản phẩm qua PUT /api/products/<id>."""
        self.ensure_authenticated()
        return self._request("PUT", f"api/products/{product_id}", payload=product_data)

    def push_quick_purchase(
        self,
        supplier_name: str = "",
        supplier_id: str = "",
        items: list[dict[str, Any]] | None = None,
        note: str = "Tạo phiếu nhập từ Agent Portal",
        final_status: str = "received",
    ) -> dict[str, Any]:
        """
        Tạo phiếu nhập hàng qua POST /api/purchases/quick-create.
        items: [{"product_id": int, "quantity": float, "unit_price": float}]
        Ưu tiên dùng supplier_id để tránh nhầm lẫn hoặc tạo trùng lặp.
        """
        self.ensure_authenticated()
        payload = {
            "supplier_id": supplier_id,
            "supplier_name": supplier_name,
            "items": items or [],
            "note": note,
            "final_status": final_status,
        }
        return self._request("POST", "api/purchases/quick-create", payload=payload)

    def push_quick_order(
        self,
        customer_name: str,
        items: list[dict[str, Any]],
        note: str = "Đơn xuất từ Agent Portal",
        payment_status: str = "paid",
    ) -> dict[str, Any]:
        """
        Tạo và commit đơn hàng xuất trực tiếp qua POST /api/orders/quick-create.
        items: [{"product_id": int, "quantity": float, "unit_price": float}]
        """
        self.ensure_authenticated()
        payload = {
            "customer_name": customer_name,
            "items": items,
            "note": note,
            "payment_status": payment_status,
        }
        return self._request("POST", "api/orders/quick-create", payload=payload)

    def get_product_history(self, query: str | int, all_time: bool = False) -> dict[str, Any]:
        """Lấy lịch sử giao dịch và 2 lần nhập gần nhất của sản phẩm. Mặc định chỉ lấy giao dịch từ 2 lần nhập gần nhất đến nay."""
        self.ensure_authenticated()
        state = self._request("GET", "api/state")
        products = state.get("products", [])

        target_prod = None
        q_str = str(query).strip()
        if q_str.isdigit():
            p_int = int(q_str)
            target_prod = next((p for p in products if p.get("id") == p_int), None)

        if not target_prod:
            q_lower = q_str.lower()
            q_no = _strip_accents(q_str)
            for p in products:
                p_name = p.get("name", "")
                if q_lower in p_name.lower() or (q_no and q_no in _strip_accents(p_name)):
                    target_prod = p
                    break

        if not target_prod:
            raise ValueError(f"Không tìm thấy sản phẩm khớp với '{query}'.")

        p_id = target_prod["id"]

        # Lấy biến động kho từ API movements
        movements_res = self._request("GET", f"api/product-movements?product_id={p_id}")
        movements = movements_res.get("movements", []) if isinstance(movements_res, dict) else []

        # Lấy các lần nhập hàng từ state["purchases"]
        all_purchases = state.get("purchases", [])
        product_purchases = []
        for pur in all_purchases:
            items = pur.get("items", [])
            for item in items:
                it_id = item.get("product_id") or item.get("productId")
                if it_id == p_id:
                    unit_cost = item.get("unit_cost") or item.get("unitCost") or item.get("price") or 0
                    product_purchases.append({
                        "purchase_code": pur.get("receipt_code") or pur.get("receiptCode") or pur.get("id"),
                        "date": pur.get("created_at") or pur.get("createdAt") or pur.get("orderedAt") or "",
                        "supplier_name": pur.get("supplier_name") or pur.get("supplierName") or "Chưa rõ",
                        "quantity": item.get("quantity", 0),
                        "unit_cost": float(unit_cost),
                        "status": pur.get("status", ""),
                        "note": pur.get("note", "")
                    })

        product_purchases.sort(key=lambda x: str(x.get("date", "")), reverse=True)
        recent_purchases = product_purchases[:2]

        # Mặc định chỉ lấy các biến động/giao dịch từ 2 lần nhập gần nhất đến nay
        cutoff_date = ""
        filtered_movements = movements
        if recent_purchases and not all_time:
            # Lấy mốc thời gian của lần nhập cũ hơn trong 2 lần nhập gần nhất
            cutoff_date = str(recent_purchases[-1].get("date", ""))[:19]
            if cutoff_date:
                filtered_movements = [
                    m for m in movements
                    if str(m.get("created_at") or m.get("date") or "")[:19] >= cutoff_date
                ]

        return {
            "product": target_prod,
            "product_id": p_id,
            "product_name": target_prod.get("name"),
            "unit": target_prod.get("unit", ""),
            "current_stock": target_prod.get("stock", target_prod.get("current_stock", 0)),
            "price": target_prod.get("price", 0),
            "sale_price": target_prod.get("sale_price", 0),
            "recent_purchases": recent_purchases,
            "movements": filtered_movements,
            "total_movements_count": len(movements),
            "cutoff_date": cutoff_date,
            "all_time": all_time,
        }


def _format_table(headers: list[str], rows: list[list[str]]) -> str:
    """Format bảng markdown đẹp mắt."""
    col_widths = [len(h) for h in headers]
    for row in rows:
        for idx, val in enumerate(row):
            col_widths[idx] = max(col_widths[idx], len(str(val)))

    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    sep_line = "-|-".join("-" * col_widths[i] for i in range(len(headers)))
    row_lines = [
        " | ".join(str(val).ljust(col_widths[i]) for i, val in enumerate(row))
        for row in rows
    ]
    return f"| {header_line} |\n| {sep_line} |\n" + "\n".join(f"| {r} |" for r in row_lines)


def main():
    parser = argparse.ArgumentParser(description="Quản lý Vận hành Headless Remote cho Debian Server")
    parser.add_argument("--env", choices=["staging", "prod", "production"], default="", help="Môi trường mục tiêu (mặc định: staging)")
    parser.add_argument("--url", default=None, help="URL máy chủ (mặc định từ env hoặc config)")
    parser.add_argument("--user", default=None, help="Tài khoản Master Admin")
    parser.add_argument("--password", default=None, help="Mật khẩu Master Admin")
    subparsers = parser.add_subparsers(dest="action", help="Lệnh thao tác")

    # 1. status
    subparsers.add_parser("status", help="Kiểm tra kết nối và trạng thái máy chủ")

    # 2. products
    prod_parser = subparsers.add_parser("products", help="Xem danh sách sản phẩm trên server")
    prod_parser.add_argument("--search", default="", help="Từ khóa tìm kiếm")
    prod_parser.add_argument("--limit", type=int, default=20, help="Số lượng tối đa")

    # 3. preview
    prev_parser = subparsers.add_parser("preview", help="Xét kỹ & thẩm định dữ liệu trước khi đẩy lên")
    prev_parser.add_argument("file_or_json", help="Đường dẫn file JSON hoặc chuỗi JSON")

    # 4. push-products
    push_prod_parser = subparsers.add_parser("push-products", help="Đẩy dữ liệu sản phẩm lên server")
    push_prod_parser.add_argument("file_or_json", help="Đường dẫn file JSON hoặc chuỗi JSON")

    # 5. push-adjustment
    adj_parser = subparsers.add_parser("push-adjustment", help="Đẩy phiếu kiểm kê điều chỉnh kho")
    adj_parser.add_argument("file_or_json", help="Đường dẫn file JSON chứa items và reason")

    # 6. push-purchase
    pur_parser = subparsers.add_parser("push-purchase", help="Đẩy phiếu nhập hàng")
    pur_parser.add_argument("file_or_json", help="File JSON chứa supplier_name, items, note")

    # 7. push-order
    ord_parser = subparsers.add_parser("push-order", help="Đẩy đơn hàng xuất kho")
    ord_parser.add_argument("file_or_json", help="File JSON chứa customer_name, items, note")

    # 8. suppliers
    sup_parser = subparsers.add_parser("suppliers", help="Xem danh sách nhà cung cấp trên server")
    sup_parser.add_argument("--search", default="", help="Từ khóa tìm kiếm theo tên hoặc SĐT")

    # 9. deploy-release
    dep_parser = subparsers.add_parser("deploy-release", help="Triển khai gói sản phẩm bảo lưu lên máy chủ")
    dep_parser.add_argument("--manifest", default="data/staged_releases/cha_bao_rong_bien.json", help="Đường dẫn file manifest JSON")
    dep_parser.add_argument("--supplier-id", default="", help="Mã ID nhà cung cấp chính xác trên server đích")
    dep_parser.add_argument("--supplier-query", default="", help="Tên hoặc từ khóa NCC để đối soát tự động")
    dep_parser.add_argument("--allow-create-supplier", action="store_true", help="Cho phép tự động tạo NCC mới nếu chưa có trên server")
    dep_parser.add_argument("--with-initial-inventory", action="store_true", help="Tạo phiếu nhập kho ban đầu (chỉ khi có xác nhận tường minh)")

    # 10. history
    hist_parser = subparsers.add_parser("history", help="Xem lịch sử giao dịch và các lần nhập gần nhất của sản phẩm")
    hist_parser.add_argument("products", nargs="+", help="Danh sách ID hoặc Tên sản phẩm cần xem")
    hist_parser.add_argument("--all-time", "--all", action="store_true", help="Hiển thị toàn bộ lịch sử từ trước đến nay thay vì từ 2 lần nhập gần nhất")

    # 11. inspect
    insp_parser = subparsers.add_parser("inspect", help="Tra cứu đơn hàng của khách và sản phẩm Chả thì là")
    insp_parser.add_argument("--customer", default="Nguyệt", help="Tên hoặc từ khóa khách hàng")

    # 12. lot-outbound-report
    lot_parser = subparsers.add_parser("lot-outbound-report", help="Xuất báo cáo xuất hàng theo lô (CSV)")
    lot_parser.add_argument("--out", default="bao_cao_xuat_hang_theo_lo.csv", help="Đường dẫn file CSV đầu ra")

    # 13. merge-product
    merge_parser = subparsers.add_parser("merge-product", help="Gộp tồn sản phẩm trùng sang sản phẩm gốc và xóa mềm bản trùng")
    merge_parser.add_argument("--from-id", type=int, required=True, help="ID sản phẩm trùng cần ẩn/xóa mềm")
    merge_parser.add_argument("--to-id", type=int, required=True, help="ID sản phẩm gốc nhận nhập bù")
    merge_parser.add_argument("--qty", type=float, required=True, help="Số lượng quy đổi nhập vào sản phẩm gốc")
    merge_parser.add_argument("--unit-price", type=float, required=True, help="Đơn giá nhập quy đổi")
    merge_parser.add_argument("--supplier-id", default="", help="ID nhà cung cấp")
    merge_parser.add_argument("--supplier-name", default="Chay Khai Tâm", help="Tên nhà cung cấp")

    # 14. settle-unpaid
    settle_parser = subparsers.add_parser("settle-unpaid", help="Cập nhật đã thanh toán cho toàn bộ phiếu nhập/xuất chờ thanh toán")
    settle_parser.add_argument("--commit", action="store_true", help="Thực thi cập nhật thật (mặc định chỉ chạy preview/dry-run)")

    # 15. fix-banh-khuc-lut
    subparsers.add_parser("fix-banh-khuc-lut", help="Cập nhật phiếu chờ nhập Bánh khúc lứt về 15 Cái x 6,000 đ")

    # 16. deploy-staging
    dep_parser = subparsers.add_parser("deploy-staging", help="Deploy hoặc kiểm tra trạng thái/log Staging/Production qua API_DEPLOY_URL + DEPLOY_API_TOKEN")
    dep_parser.add_argument("--site-id", default="qltp", help="Site ID trên server deploy (mặc định: qltp; Production: ttchay)")
    dep_parser.add_argument("--mode", choices=["status", "stream", "logs"], default="stream", help="status (kiểm tra), stream (deploy), hoặc logs (xem log theo khoảng thời gian)")
    dep_parser.add_argument("--branch", default="", help="Nhánh git cần deploy (tùy chọn, vd: dev hoặc codex/...)")
    dep_parser.add_argument("--service", default="", help="Tên systemd service cần restart (tùy chọn)")
    dep_parser.add_argument("--force", action="store_true", help="Ép buộc reset/deploy lại ngay cả khi local có thay đổi")
    dep_parser.add_argument("--from", dest="from_time", default="", help="Thời điểm bắt đầu ISO8601 cho --mode logs (mặc định: 00:00:00+07:00 hôm nay)")
    dep_parser.add_argument("--to", dest="to_time", default="", help="Thời điểm kết thúc ISO8601 cho --mode logs (mặc định: 23:59:59+07:00 hôm nay)")

    args = parser.parse_args()
    if not args.action:
        parser.print_help()
        sys.exit(0)

    client = RemoteStoreClient(base_url=args.url, username=args.user, password=args.password, target_env=args.env)

    try:
        if args.action == "status":
            print(f"[*] Đang kết nối tới máy chủ: {client.base_url}")
            status = client.get_status()
            print(f"[+] Trạng thái hệ thống: {status.get('app', {}).get('name')} v{status.get('app', {}).get('version')}")
            print(f"    Admin path: {status.get('admin_path')}")
            print(f"    Enable Login: {status.get('enable_login')}")

            print("[*] Thử nghiệm đăng nhập quản trị...")
            login_res = client.login()
            print(f"[+] Đăng nhập thành công với vai trò: {login_res.get('role')} (User: {login_res.get('username')})")

            summary = client.get_summary()
            print("[+] Tổng quan tồn kho thực tế:")
            print(f"    - Tổng số mặt hàng: {summary.get('product_count')}")
            print(f"    - Tổng số lượng tồn: {summary.get('total_stock')}")
            print(f"    - Tổng giá trị kho: {summary.get('total_inventory_value', 0):,.0f} VNĐ")
            print(f"    - Số món sắp hết hàng: {summary.get('low_stock_count')}")

        elif args.action == "products":
            products = client.get_products()
            kw = args.search.strip().lower()
            if kw:
                products = [p for p in products if kw in p.get("name", "").lower() or kw in p.get("category", "").lower()]

            total_found = len(products)
            limited_prods = products[: args.limit]
            print(f"\n[+] Tìm thấy {total_found} sản phẩm trên hệ thống (Hiển thị {len(limited_prods)}):")

            headers = ["ID", "Tên sản phẩm", "ĐVT", "Giá nhập", "Giá bán", "Tồn kho", "Danh mục"]
            rows = []
            for p in limited_prods:
                rows.append([
                    str(p.get("id")),
                    p.get("name", ""),
                    p.get("unit", ""),
                    f"{float(p.get('price') or 0):,.0f}",
                    f"{float(p.get('sale_price') or 0):,.0f}",
                    str(p.get("stock", 0)),
                    p.get("category", ""),
                ])
            print(_format_table(headers, rows))

        elif args.action == "preview":
            # Đọc dữ liệu
            raw_input = args.file_or_json.strip()
            if os.path.isfile(raw_input):
                with open(raw_input, "r", encoding="utf-8") as f:
                    records = json.load(f)
            else:
                records = json.loads(raw_input)

            if isinstance(records, dict) and "records" in records:
                records = records["records"]

            report = client.preview_scrutiny_products(records)
            print("\n=======================================================")
            print("   BÁO CÁO THẨM ĐỊNH DỮ LIỆU ĐỐI SOÁT VỚI LIVE SERVER  ")
            print("=======================================================")
            print(f"Tổng số mặt hàng yêu cầu: {report['total_input']}")
            print(f"- Mặt hàng TẠO MỚI: {report['new_count']}")
            print(f"- Mặt hàng CẬP NHẬT: {report['update_count']}")

            if report["warnings"]:
                print("\n[!] CÁC CẢNH BÁO CẦN LƯU Ý:")
                for w in report["warnings"]:
                    print(f"  * {w}")

            if report["new_items"]:
                print("\n[*] DANH SÁCH MẶT HÀNG MỚI SẼ TẠO:")
                headers = ["Tên sản phẩm", "ĐVT", "Giá nhập", "Giá bán", "Tồn ban đầu", "Danh mục"]
                rows = [
                    [
                        i["name"],
                        i["unit"],
                        f"{i['price']:,.0f}",
                        f"{i['sale_price']:,.0f}",
                        str(i["stock"]),
                        i["category"],
                    ]
                    for i in report["new_items"]
                ]
                print(_format_table(headers, rows))

            if report["updated_items"]:
                print("\n[*] DANH SÁCH MẶT HÀNG CẬP NHẬT:")
                headers = ["ID", "Tên sản phẩm", "Giá nhập cũ -> mới", "Giá bán cũ -> mới", "Tồn hiện tại"]
                rows = [
                    [
                        str(i["id"]),
                        i["name"],
                        f"{i['old_price']:,.0f} -> {i['new_price']:,.0f}",
                        f"{i['old_sale_price']:,.0f} -> {i['new_sale_price']:,.0f}",
                        str(i["current_stock"]),
                    ]
                    for i in report["updated_items"]
                ]
                print(_format_table(headers, rows))

        elif args.action == "push-products":
            raw_input = args.file_or_json.strip()
            if os.path.isfile(raw_input):
                with open(raw_input, "r", encoding="utf-8") as f:
                    records = json.load(f)
            else:
                records = json.loads(raw_input)

            if isinstance(records, dict) and "records" in records:
                records = records["records"]

            print(f"[*] Đang đẩy {len(records)} mặt hàng lên hệ thống Debian...")
            res = client.push_products_batch(records)
            print("[+] KẾT QUẢ TỪ MÁY CHỦ:")
            print(f"    - Message: {res.get('message')}")
            print(f"    - Đã tạo mới: {res.get('imported_count', 0)}")
            print(f"    - Đã cập nhật: {res.get('updated_count', 0)}")
            if res.get("skipped_count"):
                print(f"    - Bỏ qua: {res.get('skipped_count')}")

        elif args.action == "push-adjustment":
            raw_input = args.file_or_json.strip()
            data = json.load(open(raw_input, "r", encoding="utf-8")) if os.path.isfile(raw_input) else json.loads(raw_input)
            res = client.push_inventory_adjustment(data.get("items", []), data.get("reason", "Kiểm kê từ Agent"))
            print(f"[+] Điều chỉnh tồn kho thành công: {res.get('message', 'OK')}")

        elif args.action == "push-purchase":
            raw_input = args.file_or_json.strip()
            data = json.load(open(raw_input, "r", encoding="utf-8")) if os.path.isfile(raw_input) else json.loads(raw_input)
            res = client.push_quick_purchase(
                supplier_id=data.get("supplier_id", ""),
                supplier_name=data.get("supplier_name", "Nhà cung cấp chung"),
                items=data.get("items", []),
                note=data.get("note", "Nhập hàng từ Agent Portal"),
                final_status=data.get("final_status", "received"),
            )
            p_code = (res.get("purchase") or {}).get("receiptCode") or res.get("document_id") or res.get("id")
            print(f"[+] Tạo phiếu nhập hàng thành công! Mã chứng từ: {p_code} (status={data.get('final_status', 'received')})")

        elif args.action == "push-order":
            raw_input = args.file_or_json.strip()
            data = json.load(open(raw_input, "r", encoding="utf-8")) if os.path.isfile(raw_input) else json.loads(raw_input)
            order_list = []
            if isinstance(data, list):
                order_list = data
            elif isinstance(data, dict) and "orders" in data:
                order_list = data["orders"]
            else:
                order_list = [data]

            print(f"[*] Đang chuẩn bị tạo {len(order_list)} đơn xuất hàng...")
            for idx, od in enumerate(order_list, start=1):
                cust = od.get("customer_name", "Khách lẻ")
                items = od.get("items", [])
                note = od.get("note", "Đơn hàng từ Agent Portal")
                payment_status = od.get("payment_status", "paid")
                res = client.push_quick_order(
                    customer_name=cust,
                    items=items,
                    note=note,
                    payment_status=payment_status,
                )
                doc_id = res.get("document_id") or res.get("id") or res.get("order_id")
                print(f"[+] [{idx}/{len(order_list)}] Tạo đơn thành công cho '{cust}': Mã đơn {doc_id} ({len(items)} mặt hàng)")

        elif args.action == "suppliers":
            suppliers = client.get_suppliers()
            kw = args.search.strip().lower()
            if kw:
                suppliers = [
                    s for s in suppliers
                    if kw in s.get("name", "").lower() or kw in s.get("phone", "").lower() or kw in s.get("address", "").lower()
                ]
            print(f"\n[+] Tìm thấy {len(suppliers)} nhà cung cấp trên hệ thống:")
            headers = ["STT", "ID", "Tên nhà cung cấp", "Số điện thoại", "Địa chỉ"]
            rows = []
            for idx, s in enumerate(suppliers, start=1):
                rows.append([
                    str(idx),
                    s.get("id", ""),
                    s.get("name", ""),
                    s.get("phone", ""),
                    s.get("address", ""),
                ])
            print(_format_table(headers, rows))

        elif args.action == "deploy-release":
            manifest_path = Path(args.manifest)
            if not manifest_path.is_file():
                print(f"[!] Không tìm thấy manifest: {manifest_path}", file=sys.stderr)
                sys.exit(1)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            print(f"[*] Đang chuẩn bị triển khai gói: {manifest.get('release_code')}")
            print(f"[*] Máy chủ mục tiêu: {client.base_url}")

            client.ensure_authenticated()

            # 1. Đối soát NCC
            sup_query = args.supplier_query or manifest.get("initial_inventory", {}).get("supplier_query", "")
            target_sup = None
            if args.supplier_id:
                sup, _ = client.resolve_supplier(args.supplier_id)
                target_sup = sup
            elif sup_query:
                sup, matches = client.resolve_supplier(sup_query)
                if sup:
                    target_sup = sup
                elif matches:
                    print(f"[!] Tìm thấy nhiều NCC khớp với '{sup_query}':")
                    for m in matches:
                        print(f"    - ID: {m.get('id')} | Tên: {m.get('name')}")
                    print("[!] Vui lòng chỉ định chính xác --supplier-id để tránh nhầm lẫn.", file=sys.stderr)
                    sys.exit(1)

            if not target_sup:
                if args.allow_create_supplier and sup_query:
                    print(f"[*] NCC '{sup_query}' chưa có trên hệ thống. Sẽ tự động tạo mới theo yêu cầu.")
                    target_sup = {"id": "", "name": sup_query.strip()}
                else:
                    print(f"[!] Không tìm thấy NCC khớp với '{args.supplier_id or sup_query}'.", file=sys.stderr)
                    print("[*] Danh sách NCC đang có trên server:")
                    for s in client.get_suppliers():
                        print(f"    - ID: {s.get('id')} | Tên: {s.get('name')}")
                    sys.exit(1)

            print(f"[+] Đã khớp chính xác NCC: {target_sup.get('name')} (ID: {target_sup.get('id')})")

            # 2. Upload ảnh
            uploaded_urls = []
            for item in manifest.get("source_images", []):
                target_img = item
                if isinstance(item, dict):
                    loc = item.get("local_path", "")
                    if loc and Path(loc).is_file():
                        target_img = loc
                    else:
                        target_img = item.get("fallback_url", "")
                print(f"[*] Đang tải ảnh: {target_img}...")
                url = client.upload_image(target_img)
                uploaded_urls.append(url)
                print(f"    -> Đã tải thành công: {url}")

            # 3. Tạo hoặc cập nhật sản phẩm nếu đã có
            prod_payload = dict(manifest.get("product", {}))
            prod_name = prod_payload.get("name", "").strip()
            existing_prods = client.get_products()
            found_prod = next((p for p in existing_prods if p.get("name", "").strip().lower() == prod_name.lower()), None)

            if found_prod:
                prod_id = found_prod.get("id")
                print(f"[+] Sản phẩm '{prod_name}' đã có trên server với ID: {prod_id}. Đang cập nhật thông tin và ảnh...")
                # Giữ lại ảnh cũ trên server nếu không bật replace_images, tránh ghi đè mất ảnh đã có
                existing_images = [u for u in (found_prod.get("images") or []) if u]
                if manifest.get("replace_images"):
                    merged_images = list(uploaded_urls)
                else:
                    merged_images = list(existing_images)
                    for u in uploaded_urls:
                        if u and u not in merged_images:
                            merged_images.append(u)
                prod_payload["images"] = merged_images
                for field in ("details", "recipe", "note"):
                    if not prod_payload.get(field) and found_prod.get(field):
                        prod_payload[field] = found_prod.get(field)
                client.update_product(prod_id, prod_payload)
            else:
                prod_payload["images"] = uploaded_urls
                print(f"[*] Đang tạo sản phẩm: {prod_name}...")
                created_prod = client.create_product(prod_payload)
                prod_id = (
                    created_prod.get("product", {}).get("id")
                    or created_prod.get("id")
                    or created_prod.get("product_id")
                )
                print(f"[+] Tạo sản phẩm thành công! ID mới trên server: {prod_id}")

            # 4. Nhập kho ban đầu (chỉ khi có yêu cầu và xác nhận tường minh)
            qty = 0.0
            if args.with_initial_inventory:
                init_inv = manifest.get("initial_inventory", {})
                qty = float(init_inv.get("quantity_base_units", 0))
                cost = float(init_inv.get("unit_cost", 0))
                if qty > 0 and cost > 0:
                    print(f"[*] Đang tạo phiếu nhập kho ban đầu ({qty} đơn vị x {cost:,.0f} đ)...")
                    pur_res = client.push_quick_purchase(
                        supplier_id=target_sup.get("id", ""),
                        supplier_name=target_sup.get("name", ""),
                        items=[{"product_id": prod_id, "quantity": qty, "unit_price": cost}],
                        note=f"Nhập hàng ban đầu cho sản phẩm mới {prod_payload.get('name')}"
                    )
                    pur_id = pur_res.get("document_id") or pur_res.get("id")
                    print(f"[+] Đã tạo phiếu nhập kho thành công! Mã phiếu: {pur_id}")
            else:
                print("[*] Bỏ qua bước tạo phiếu nhập kho ban đầu (sẽ nhập kho sau khi người dùng xác nhận số lượng thực tế).")

            print("\n" + "="*50)
            print("[V] HOÀN TẤT TRIỂN KHAI LÊN SERVER THÀNH CÔNG!")
            print(f"    - Tên sản phẩm : {prod_payload.get('name')}")
            print(f"    - ID Sản phẩm  : {prod_id}")
            print(f"    - Giá bán      : {prod_payload.get('sale_price'):,.0f} đ / {prod_payload.get('unit')}")
            print(f"    - Nhà cung cấp : {target_sup.get('name')} (Mã: {target_sup.get('id')})")
            print(f"    - Tồn ban đầu  : {qty} {prod_payload.get('unit')}")
            print(f"    - Số ảnh đã gắn: {len(uploaded_urls)}")
            print("="*50 + "\n")

        elif args.action == "history":
            for q in args.products:
                try:
                    hist = client.get_product_history(q, all_time=getattr(args, "all_time", False))
                    prod = hist["product"]
                    print("\n" + "=" * 70)
                    print(f"THÔNG TIN SẢN PHẨM: {hist['product_name']} (Mã ID: {hist['product_id']})")
                    print(f"  - Đơn vị tính: {hist['unit']}")
                    print(f"  - Tồn kho hiện tại: {hist['current_stock']} {hist['unit']}")
                    print(f"  - Giá bán niêm yết: {hist['sale_price']:,.0f} đ")
                    print(f"  - Giá nhập mặc định: {hist['price']:,.0f} đ" if hist['price'] else "  - Giá nhập mặc định: Chưa cài đặt")
                    print("-" * 70)

                    # 1. Bảng 2 lần nhập gần nhất
                    recent = hist["recent_purchases"]
                    print(f"[*] 2 LẦN NHẬP HÀNG GẦN NHẤT (Tìm thấy {len(recent)} lần):")
                    if recent:
                        rec_headers = ["Mã phiếu", "Ngày nhập", "Nhà cung cấp", "SL nhập", "Giá nhập (đ)", "Thành tiền (đ)", "Trạng thái"]
                        rec_rows = []
                        for r in recent:
                            qty = float(r.get("quantity", 0))
                            cost = float(r.get("unit_cost", 0))
                            rec_rows.append([
                                str(r.get("purchase_code", "")),
                                str(r.get("date", ""))[:19].replace("T", " "),
                                str(r.get("supplier_name", "")),
                                f"{qty:g}",
                                f"{cost:,.0f}",
                                f"{qty * cost:,.0f}",
                                str(r.get("status", ""))
                            ])
                        print(_format_table(rec_headers, rec_rows))
                    else:
                        print("    (Chưa có dữ liệu phiếu nhập hàng)")

                    # 2. Lịch sử giao dịch / biến động
                    movs = hist["movements"]
                    if hist.get("cutoff_date") and not hist.get("all_time"):
                        print(f"\n[*] LỊCH SỬ BIẾN ĐỘNG TỪ 2 LẦN NHẬP GẦN NHẤT ĐẾN NAY (Từ {hist['cutoff_date'].replace('T', ' ')} - {len(movs)}/{hist.get('total_movements_count', len(movs))} giao dịch):")
                    else:
                        print(f"\n[*] TOÀN BỘ LỊCH SỬ BIẾN ĐỘNG / GIAO DỊCH ({len(movs)} giao dịch):")
                    if movs:
                        mov_headers = ["STT", "Thời gian", "Loại", "Số lượng", "Tồn sau", "Đối tác / Khách", "Mã CT", "Ghi chú"]
                        mov_rows = []
                        for idx, m in enumerate(movs, start=1):
                            m_type = "Nhập (+)" if m.get("movement_type") == "in" else ("Xuất (-)" if m.get("movement_type") == "out" else str(m.get("movement_type", "")))
                            qty = float(m.get("quantity", 0))
                            bal = float(m.get("balance_after", 0))
                            partner = str(m.get("related_party_name") or "")
                            code = str(m.get("document_code") or "")
                            note = str(m.get("note") or "")
                            time_str = str(m.get("created_at") or m.get("date") or "")[:19].replace("T", " ")
                            mov_rows.append([
                                str(idx),
                                time_str,
                                m_type,
                                f"{qty:g}",
                                f"{bal:g}",
                                partner[:25] + ("..." if len(partner) > 25 else ""),
                                code[:18],
                                note[:35] + ("..." if len(note) > 35 else "")
                            ])
                        print(_format_table(mov_headers, mov_rows))
                    else:
                        print("    (Chưa có phát sinh biến động)")
                    print("=" * 70)
                except Exception as e:
                    print(f"[!] Lỗi khi lấy lịch sử sản phẩm '{q}': {e}", file=sys.stderr)

        elif args.action == "inspect":
            customer_q = args.customer.strip()
            print(f"[*] Đang tra cứu đơn hàng của khách '{customer_q}'...")
            client.ensure_authenticated()
            state = client._request("GET", "api/state")
            carts = state.get("carts", [])
            matched_carts = []
            q_no = _strip_accents(customer_q)
            for c in carts:
                c_name = str(c.get("customerName") or c.get("customer_name") or "")
                if customer_q.lower() in c_name.lower() or (q_no and q_no in _strip_accents(c_name)):
                    matched_carts.append(c)

            print(f"[+] Tìm thấy {len(matched_carts)} đơn hàng của khách '{customer_q}':")
            for c in matched_carts:
                status = c.get("status")
                c_code = c.get("orderCode") or c.get("id")
                c_date = str(c.get("createdAt") or c.get("created_at") or "")[:19].replace("T", " ")
                items = c.get("items", [])
                items_str = ", ".join(f"{it.get('product_name') or it.get('name')}: {it.get('quantity')}" for it in items)
                print(f"  - Mã đơn: {c_code} | Ngày: {c_date} | Trạng thái: {status} | Các món: [{items_str}] | Ghi chú: {c.get('note', '')}")

            # Tra cứu sản phẩm Chả thì là
            print("\n[*] Tra cứu sản phẩm Chả thì là (ID 132):")
            hist = client.get_product_history(132)
            print(f"  - Tên: {hist['product_name']} | Đơn vị: {hist['unit']} | Tồn: {hist['current_stock']} | Giá bán: {hist['sale_price']:,.0f} đ | Giá nhập: {hist['price']:,.0f} đ")
            print("  - 2 lần nhập gần nhất:")
            for r in hist["recent_purchases"]:
                print(f"    + {r.get('date')[:10]}: {r.get('quantity')} {hist['unit']} x {r.get('unit_cost'):,.0f} đ từ {r.get('supplier_name')}")

        elif args.action == "lot-outbound-report":
            import csv
            import sqlite3
            import tempfile

            client.ensure_authenticated()
            req = client.opener.open(client._build_url("api/admin/backup"), timeout=30)
            db_bytes = req.read()
            with tempfile.NamedTemporaryFile(suffix=".db") as tf:
                tf.write(db_bytes)
                tf.flush()
                conn = sqlite3.connect(tf.name)
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """
                    SELECT
                        t.id AS transaction_id,
                        t.created_at,
                        p.id AS product_id,
                        p.name AS product_name,
                        p.unit AS unit,
                        t.quantity AS tx_quantity,
                        COALESCE(iba.quantity, t.quantity) AS lot_quantity,
                        COALESCE(ib.batch_code, '') AS batch_code,
                        COALESCE(ib.source_receipt_code, '') AS source_receipt_code,
                        COALESCE(ib.received_at, '') AS received_at,
                        COALESCE(ib.expiry_date, '') AS expiry_date,
                        COALESCE(ib.unit_cost, 0) AS unit_cost,
                        COALESCE(t.note, '') AS note
                    FROM transactions t
                    JOIN products p ON p.id = t.product_id
                    LEFT JOIN inventory_batch_allocations iba
                        ON iba.transaction_id = t.id AND iba.direction = 'out'
                    LEFT JOIN inventory_batches ib ON ib.id = iba.batch_id
                    WHERE t.transaction_type = 'out'
                    ORDER BY t.id DESC, iba.id ASC
                    """
                ).fetchall()
                conn.close()

            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Ma_GD", "Thoi_gian_xuat", "ID_SP", "Ten_san_pham", "DVT",
                    "SL_xuat_GD", "SL_xuat_theo_lo", "Ma_lo", "Phieu_nhap_goc",
                    "Ngay_nhap_lo", "HSD_lo", "Gia_von_lo", "Ghi_chu",
                ])
                for r in rows:
                    writer.writerow([
                        r["transaction_id"],
                        r["created_at"],
                        r["product_id"],
                        r["product_name"],
                        r["unit"],
                        r["tx_quantity"],
                        r["lot_quantity"],
                        r["batch_code"] or "(Chưa gắn lô)",
                        r["source_receipt_code"],
                        r["received_at"],
                        r["expiry_date"],
                        r["unit_cost"],
                        r["note"],
                    ])

            with_lot = sum(1 for r in rows if r["batch_code"])
            without_lot = len(rows) - with_lot
            print(f"[+] Đã xuất báo cáo xuất hàng theo lô: {out_path}")
            print(f"    - Tổng số dòng xuất theo lô: {len(rows)}")
            print(f"    - Có mã lô: {with_lot} | Chưa gắn lô: {without_lot}")

        elif args.action == "merge-product":
            client.ensure_authenticated()
            prods = client.get_products()
            src = next((p for p in prods if p.get("id") == args.from_id), None)
            dst = next((p for p in prods if p.get("id") == args.to_id), None)
            if not dst:
                raise ValueError(f"Không tìm thấy sản phẩm đích ID {args.to_id}")
            if src:
                cur_stock = float(src.get("current_stock") or src.get("stock") or 0)
                if cur_stock > 0:
                    client.push_inventory_adjustment(
                        [{"product_id": args.from_id, "quantity_delta": -cur_stock}],
                        reason=f"Gộp sản phẩm trùng sang ID {args.to_id} ({dst.get('name')})",
                    )
                    print(f"[+] Đã điều chỉnh tồn ID {args.from_id} ({src.get('name')}) từ {cur_stock} về 0.")
                client._request("DELETE", f"api/products/{args.from_id}")
                print(f"[+] Đã xóa mềm sản phẩm trùng ID {args.from_id} ({src.get('name')}).")
            else:
                print(f"[*] Sản phẩm ID {args.from_id} không còn trong danh sách active.")

            pur = client.push_quick_purchase(
                supplier_id=args.supplier_id,
                supplier_name=args.supplier_name,
                items=[{
                    "product_id": args.to_id,
                    "quantity": args.qty,
                    "unit_price": args.unit_price,
                }],
                note=f"Nhập bù quy đổi từ sản phẩm trùng ID {args.from_id} (phiếu NCC {args.supplier_name} 12/12/2026)",
            )
            print(f"[+] Đã nhập {args.qty} {dst.get('unit')} x {args.unit_price:,.0f} đ vào ID {args.to_id} ({dst.get('name')}).")

        elif args.action == "settle-unpaid":
            client.ensure_authenticated()
            state = client._request("GET", "api/state")
            purchases = state.get("purchases", []) if isinstance(state, dict) else []
            carts = state.get("carts", []) if isinstance(state, dict) else []

            unpaid_purchases = [
                p for p in purchases
                if str(p.get("status") or "").strip() == "received"
                and not (p.get("deletedAt") or p.get("deleted_at"))
            ]
            unpaid_carts = [
                c for c in carts
                if str(c.get("status") or "").strip() == "completed"
                and str(c.get("paymentStatus") or c.get("payment_status") or "unpaid").strip() != "paid"
                and not (c.get("deletedAt") or c.get("deleted_at"))
            ]

            print("\n" + "=" * 70)
            print(f"THẨM ĐỊNH THANH TOÁN HÀNG LOẠT ({'COMMIT' if args.commit else 'PREVIEW / DRY-RUN'})")
            print(f"  - Phiếu nhập chờ thanh toán (received): {len(unpaid_purchases)}")
            for p in unpaid_purchases:
                p_date = str(p.get("receivedAt") or p.get("received_at") or p.get("createdAt") or p.get("created_at") or "").strip()
                p_code = p.get("receiptCode") or p.get("receipt_code") or p.get("id")
                p_sup = p.get("supplierName") or p.get("supplier_name") or "Chưa rõ"
                print(f"    + [NHẬP] {p_code} | NCC: {p_sup} | Ngày thanh toán = {p_date[:19]}")

            print(f"  - Đơn xuất chờ thanh toán (completed, unpaid): {len(unpaid_carts)}")
            for c in unpaid_carts:
                c_date = str(c.get("shippedAt") or c.get("shipped_at") or c.get("completedAt") or c.get("completed_at") or c.get("createdAt") or c.get("created_at") or "").strip()
                c_code = c.get("orderCode") or c.get("order_code") or c.get("id")
                c_cust = c.get("customerName") or c.get("customer_name") or "Khách lẻ"
                print(f"    + [XUẤT] {c_code} | Khách: {c_cust} | Ngày thanh toán = {c_date[:19]}")
            print("=" * 70)

            if args.commit:
                ok_p, ok_c = 0, 0
                for p in unpaid_purchases:
                    p_date = str(p.get("receivedAt") or p.get("received_at") or p.get("createdAt") or p.get("created_at") or "").strip()
                    client._request("POST", "api/purchases/payment", payload={
                        "purchase_id": p.get("id"),
                        "paid_at": p_date[:10] if len(p_date) >= 10 else p_date,
                    })
                    ok_p += 1
                for c in unpaid_carts:
                    c_date = str(c.get("shippedAt") or c.get("shipped_at") or c.get("completedAt") or c.get("completed_at") or c.get("createdAt") or c.get("created_at") or "").strip()
                    client._request("POST", "api/carts/payment", payload={
                        "cart_id": c.get("id"),
                        "payment_status": "paid",
                        "paid_at": c_date[:10] if len(c_date) >= 10 else c_date,
                    })
                    ok_c += 1
                print(f"[+] HOÀN TẤT: Đã thanh toán {ok_p} phiếu nhập và {ok_c} đơn xuất.")

        elif args.action == "fix-banh-khuc-lut":
            client.ensure_authenticated()
            state = client._request("GET", "api/state")
            purchases = state.get("purchases", []) if isinstance(state, dict) else []
            target = next(
                (
                    p for p in purchases
                    if str(p.get("status") or "").strip() == "ordered"
                    and any(int(it.get("productId") or it.get("product_id") or 0) == 130 for it in (p.get("items") or []))
                ),
                None,
            )
            if not target:
                raise ValueError("Không tìm thấy phiếu chờ nhập (ordered) có Bánh khúc lứt (ID 130).")
            res = client._request("POST", "api/purchases/quick-create", payload={
                "target_purchase_id": target.get("id"),
                "supplier_id": target.get("supplierId") or "supplier_1777732607758_vjpck0",
                "supplier_name": target.get("supplierName") or "Chị Chính - tòa Alpha 81 - Trần Thái Tông",
                "note": target.get("note") or "Chờ nhập Bánh khúc lứt + Bánh khúc + Bánh bao - 20/12/2026",
                "final_status": "ordered",
                "items": [
                    {
                        "product_id": 130,
                        "quantity": 15,
                        "inputQuantity": 15,
                        "inputUnit": "Cái",
                        "conversionFactor": 1,
                        "unit_price": 6000,
                        "unitCost": 6000,
                    },
                    {
                        "product_id": 118,
                        "quantity": 25,
                        "unit_price": 6000,
                    },
                    {
                        "product_id": 117,
                        "quantity": 20,
                        "unit_price": 6000,
                    },
                ],
            })
            updated = res.get("purchase") or {}
            print(f"[+] Đã cập nhật phiếu {updated.get('id')} (status={updated.get('status')}):")
            for it in updated.get("items") or []:
                print(f"    - {it.get('productName')}: {it.get('inputQuantity')} {it.get('inputUnit')} x {it.get('unitCost'):,.0f} đ (base qty={it.get('quantity')})")

        elif args.action == "deploy-staging":
            deploy_base = os.environ.get("API_DEPLOY_URL", "").strip().rstrip("/")
            deploy_token = os.environ.get("DEPLOY_API_TOKEN", "").strip()
            if not deploy_base or not deploy_token:
                raise RuntimeError("Thiếu biến môi trường API_DEPLOY_URL hoặc DEPLOY_API_TOKEN.")
            if not deploy_base.startswith(("http://", "https://")):
                deploy_base = "https://" + deploy_base
            site_id = args.site_id.strip()
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            status_url = f"{deploy_base}/deploy_action.php?action=status&site_id={urllib.parse.quote(site_id)}"
            req = urllib.request.Request(status_url, headers={"Authorization": f"Bearer {deploy_token}"})
            with urllib.request.urlopen(req, context=ctx, timeout=20) as resp:
                status_data = json.loads(resp.read().decode("utf-8", errors="replace"))
            actual_site_id = status_data.get("site_id")
            if actual_site_id != site_id:
                raise RuntimeError(f"Server deploy trả về site_id={actual_site_id!r} (khác {site_id!r}); kiểm tra lại sites.json!")
            print(f"[+] Site '{site_id}': {status_data.get('site', {}).get('name')} | status={status_data.get('server_status')} | commit={status_data.get('git_commit')}")

            if args.mode == "stream":
                stream_params = {"action": "stream", "site_id": site_id}
                if getattr(args, "branch", "").strip():
                    stream_params["branch"] = args.branch.strip()
                if getattr(args, "service", "").strip():
                    stream_params["service"] = args.service.strip()
                if getattr(args, "force", False):
                    stream_params["force"] = "1"
                stream_url = f"{deploy_base}/deploy_action.php?{urllib.parse.urlencode(stream_params)}"
                req2 = urllib.request.Request(stream_url, headers={"Authorization": f"Bearer {deploy_token}"})
                with urllib.request.urlopen(req2, context=ctx, timeout=180) as resp2:
                    for raw_line in resp2:
                        line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
                        if not line.startswith("data: "):
                            continue
                        try:
                            evt = json.loads(line[6:])
                        except json.JSONDecodeError:
                            print(line)
                            continue
                        etype = evt.get("type")
                        if etype == "log":
                            print(evt.get("text", ""))
                        elif etype == "done":
                            print(f"[+] {evt.get('message', 'Deploy xong.')} (duration={evt.get('duration')}, success={evt.get('success')})")
                            if not evt.get("success"):
                                sys.exit(1)
            elif args.mode == "logs":
                from datetime import datetime, timezone, timedelta
                vn_today = (datetime.now(timezone.utc) + timedelta(hours=7)).strftime("%Y-%m-%d")
                from_time = (getattr(args, "from_time", "") or f"{vn_today}T00:00:00+07:00").strip()
                to_time = (getattr(args, "to_time", "") or f"{vn_today}T23:59:59+07:00").strip()
                logs_url = f"{deploy_base}/sites_api.php?{urllib.parse.urlencode({'action': 'deploy_logs_range', 'site_id': site_id, 'from': from_time, 'to': to_time})}"
                req_logs = urllib.request.Request(logs_url, headers={"Authorization": f"Bearer {deploy_token}"})
                with urllib.request.urlopen(req_logs, context=ctx, timeout=20) as resp_logs:
                    logs_data = json.loads(resp_logs.read().decode("utf-8", errors="replace"))
                if not logs_data.get("success"):
                    raise RuntimeError(logs_data.get("error") or "Không lấy được danh sách log deploy.")
                entries = logs_data.get("logs") or []
                print(f"[+] Tìm thấy {len(entries)} file log deploy ({from_time} -> {to_time}):")
                for entry in entries:
                    print(f"\n--- {entry.get('file')} ({entry.get('time')}, {entry.get('bytes')} bytes) ---")
                    print(str(entry.get("log") or "").rstrip())

    except Exception as exc:
        print(f"\n[!] LỖI THỰC THI: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

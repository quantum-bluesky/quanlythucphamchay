#!/usr/bin/env python3
"""
Batch vận hành ngày 22/12/2026 cho Production (chạy qua GitHub Actions hoặc remote_ops):
1. Xác nhận nhập kho (received) và thanh toán (paid) ngày 2026-12-22 cho 2 phiếu chờ nhập (Chị Chính & Chị Dung Chay).
2. Kiểm tra tồn Chả quế (ID 37): nếu thiếu (< 1), điều chỉnh +1 gói để xuất đơn Vân F0610.
3. Tạo 8 đơn xuất ngày 2026-12-22 và đánh dấu đã thanh toán ngày 2026-12-22:
   - Vân F0610 Feliz Homes: 2 bánh khúc + 2 bánh bao + 1 gói chả quế (40k), giảm giá 20k => 52k
   - Thủy F0509 Feliz Homes: 5 bánh khúc lứt => 60k
   - Ngọc A Di Đà Phật (F2412 Feliz Homes): 5 bánh khúc lứt (Biếu 0đ)
   - Cô Nga: 3 bánh khúc + 5 bánh bao + 1 bánh giò (Biếu 0đ)
   - Ông bà nội & cháu Trâm: 2 bánh giò + 5 bánh khúc lứt + 5 bánh bao (Biếu 0đ)
   - Cháu Ngân (gia sư tiếng Anh): 3 bánh khúc + 1 bánh giò (Cho 0đ)
   - Hằng hoa (ngõ Gốc Đề): 3 bánh giò (45k - 5k => 40k)
   - Thủy F2416 Feliz Homes: 5 bánh bao (40k) + 5 bánh khúc (tặng 0đ) => 40k
4. Điều chỉnh tồn nhà dùng hết Bánh khúc (ID 118) và Bánh bao (ID 117) về 0.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from remote_ops import RemoteStoreClient, _strip_accents


def find_customer_id(customers: list[dict], keywords: list[str]) -> str:
    for cu in customers:
        name_norm = _strip_accents(str(cu.get("name") or ""))
        if all(_strip_accents(kw) in name_norm for kw in keywords):
            return str(cu.get("id") or "")
    return ""


def get_product_stock(client: RemoteStoreClient, product_id: int) -> float:
    res = client._request("GET", f"api/product-movements?product_id={product_id}")
    summary = res.get("summary") or {}
    return float(summary.get("current_stock") or 0)


def inspect_20261222(client: RemoteStoreClient) -> int:
    state = client._request("GET", "api/state")
    print("=== ĐƠN HÀNG NGÀY 2026-12-22 TRÊN PRODUCTION ===")
    matched_carts = []
    for cart in state.get("carts") or []:
        created_at = str(cart.get("createdAt") or "")
        paid_at = str(cart.get("paidAt") or "")
        if created_at.startswith("2026-12-22") or paid_at.startswith("2026-12-22"):
            matched_carts.append(cart)

    if not matched_carts:
        print("  [!] Không tìm thấy đơn hàng nào có createdAt/paidAt = 2026-12-22!")
    for idx, cart in enumerate(matched_carts, 1):
        items = cart.get("items") or []
        subtotal = sum(float(i.get("quantity") or 0) * float(i.get("unitPrice") or i.get("unit_price") or 0) for i in items)
        discount = float(cart.get("discountAmount") or cart.get("discount_amount") or 0)
        total = max(0.0, subtotal - discount)
        items_str = ", ".join(
            f"{i.get('productName') or i.get('product_name')} x{i.get('quantity')} ({int(float(i.get('unitPrice') or i.get('unit_price') or 0)):,}đ)"
            for i in items
        )
        print(
            f"  {idx}. {cart.get('orderCode') or cart.get('id')} | {cart.get('customerName')} "
            f"| status={cart.get('status')} | pay={cart.get('paymentStatus')} "
            f"| created={cart.get('createdAt')} | paidAt={cart.get('paidAt')} "
            f"| giảm={int(discount):,}đ | tổng={int(total):,}đ | [{items_str}]"
        )

    print("\n=== PHIẾU NHẬP CHỊ CHÍNH & CHỊ DUNG CHAY (GẦN ĐÂY) ===")
    for pu in state.get("purchases") or []:
        sup_norm = _strip_accents(str(pu.get("supplierName") or pu.get("supplier") or ""))
        if ("chinh" in sup_norm or "dung chay" in sup_norm) and str(pu.get("createdAt") or "").startswith("2026-12"):
            print(
                f"  - {pu.get('id')} | {pu.get('supplierName') or pu.get('supplier')} "
                f"| status={pu.get('status')} | pay={pu.get('paymentStatus')} "
                f"| receivedAt={pu.get('receivedAt')} | paidAt={pu.get('paidAt')}"
            )
    return 0


import copy


def fix_20261222_prod(client: RemoteStoreClient) -> int:
    state = client._request("GET", "api/state")
    zero_names = {
        "Ngọc A Di Đà Phật - F2412 Feliz Homes",
        "Cô Nga",
        "Ông bà nội & cháu Trâm",
        "Cháu Ngân (gia sư tiếng Anh)",
    }

    # 1. Hủy & tạo lại 4 đơn biếu/cho (0đ) + Thủy F2416 (40k - bánh khúc tặng 0đ)
    for cart in state.get("carts") or []:
        if not str(cart.get("createdAt") or "").startswith("2026-12-22"):
            continue
        if cart.get("status") != "completed":
            continue
        cname = cart.get("customerName") or ""
        items = cart.get("items") or []
        subtotal = sum(float(i.get("unitPrice") or 0) * float(i.get("quantity") or 0) for i in items)
        discount = float(cart.get("discountAmount") or 0)
        total = max(0.0, subtotal - discount)

        need_fix = (cname in zero_names and total > 0) or (cname == "Thủy F2416 Feliz Homes" and total > 40000)
        if not need_fix:
            continue

        cid = cart["id"]
        req_res = client._request("POST", f"api/orders/{cid}/cancel-request", payload={"reason": "Cập nhật đúng giá đơn ngày 22/12"})
        req_obj = req_res.get("request") or {}
        rid = req_obj.get("request_id") or req_obj.get("id")
        if req_obj.get("status") != "approved" and rid:
            client._request("POST", f"api/document-cancel-requests/{rid}/approve", payload={})

        new_items = [
            {
                "product_id": i.get("productId") or i.get("product_id"),
                "quantity": i.get("quantity"),
                "unit_price": 0,
            }
            for i in items
        ]
        new_res = client._request("POST", "api/orders/quick-create", payload={
            "customer_id": cart.get("customerId") or "",
            "customer_name": cname,
            "document_date": "2026-12-22",
            "note": cart.get("note") or "",
            "items": new_items,
            "final_status": "completed",
            "mark_paid": False,
        })
        new_cart = copy.deepcopy(new_res["cart"])
        for it in new_cart.get("items") or []:
            pid = it.get("productId") or it.get("product_id")
            if cname in zero_names or (cname == "Thủy F2416 Feliz Homes" and pid == 118):
                it["unitPrice"] = 0
                it["unit_price"] = 0
        client._request("POST", "api/admin/orders/edit-locked", payload={
            "cart": new_cart,
            "adminEditReason": "Chuẩn hóa giá đơn biếu/tặng ngày 22/12",
        })
        client._request("POST", "api/carts/payment", payload={
            "cart_id": new_cart["id"],
            "payment_status": "paid",
            "paid_at": "2026-12-22",
        })
        print(f"  [+] Đã sửa {cname} -> {new_cart.get('orderCode')} (paid_at=2026-12-22)")

    # 2. Đánh dấu đã thanh toán cho các phiếu nhập ngày 2026-12-22 đang ở trạng thái received
    state = client._request("GET", "api/state")
    for pu in state.get("purchases") or []:
        if pu.get("status") == "received" and str(pu.get("receivedAt") or "").startswith("2026-12-22"):
            sup_norm = _strip_accents(str(pu.get("supplierName") or pu.get("supplier") or ""))
            if "chinh" in sup_norm or "dung chay" in sup_norm:
                pay = client._request("POST", "api/purchases/payment", payload={
                    "purchase_id": pu["id"],
                    "paid_at": "2026-12-22",
                })
                print(f"  [+] Thanh toán phiếu nhập {pu.get('supplierName')}: {pay.get('message')}")

    print()
    return inspect_20261222(client)


def fix_stock_and_nga(client: RemoteStoreClient) -> int:
    # 1. Cập nhật địa chỉ Cô Nga -> ngõ 44 Bùi Ngọc Dương
    state = client._request("GET", "api/state")
    nga_customers = [
        cu for cu in (state.get("customers") or [])
        if str(cu.get("name") or "").strip().lower() == "cô nga"
    ]
    if nga_customers:
        nga = copy.deepcopy(nga_customers[0])
        nga["address"] = "ngõ 44 Bùi Ngọc Dương"
        imp_res = client._request("POST", "api/admin/import/customers", payload={
            "format": "json",
            "records": [nga],
        })
        print(f"[+] Cập nhật địa chỉ Cô Nga ({nga.get('id')}): {imp_res.get('message')}")
    else:
        print("[!] Không tìm thấy khách hàng 'Cô Nga' trong danh sách customers.")

    # 2. Điều chỉnh tồn kho Bánh khúc (118) và Bánh bao (117) về 0
    for pid, label, reason in [
        (118, "Bánh khúc", "Nhà dùng hết bánh khúc (ngày 22/12)"),
        (117, "Bánh bao chay (nhân ruốc nấm)", "Nhà dùng hết bánh bao (thắp hương, ngày 22/12)"),
    ]:
        cur = get_product_stock(client, pid)
        print(f"[*] Tồn hiện tại {label} (ID {pid}): {cur}")
        if cur > 0:
            adj = client._request("POST", "api/adjustments/inventory", payload={
                "reason": reason,
                "items": [{"product_id": pid, "quantity_delta": -cur}],
            })
            print(f"  [+] Điều chỉnh -{cur} {label} (ID {pid}): {adj.get('message')}")
        elif cur < 0:
            print(f"  [!] Cảnh báo: tồn kho {label} (ID {pid}) đang âm ({cur}).")

    print("\n=== TỒN KHO HIỆN TẠI SAU ĐIỀU CHỈNH ===")
    for pid, label in [
        (117, "Bánh bao chay (nhân ruốc nấm)"),
        (118, "Bánh khúc"),
        (119, "Bánh chưng"),
        (120, "Bánh giò"),
        (130, "Bánh khúc lứt"),
        (37, "Chả quế"),
    ]:
        print(f"  - ID {pid} ({label}): {get_product_stock(client, pid)}")
    return 0


def main() -> int:
    client = RemoteStoreClient()
    client.login()
    print(f"[*] Kết nối thành công tới: {client.base_url}")

    if "--inspect" in sys.argv:
        return inspect_20261222(client)
    if "--fix-prod" in sys.argv:
        return fix_20261222_prod(client)
    if "--fix-stock-and-nga" in sys.argv:
        return fix_stock_and_nga(client)

    state = client._request("GET", "api/state")
    purchases = state.get("purchases") or []
    customers = state.get("customers") or []

    # 1. Tìm & xác nhận nhập kho 2 phiếu chờ nhập (Chị Chính & Chị Dung Chay)
    print("\n=== 1. Xử lý 2 phiếu chờ nhập (2026-12-22) ===")
    target_purchases = []
    for pu in purchases:
        if pu.get("status") != "ordered":
            continue
        sup_norm = _strip_accents(str(pu.get("supplierName") or pu.get("supplier") or ""))
        if "chinh" in sup_norm or "dung chay" in sup_norm:
            target_purchases.append(pu)

    if not target_purchases:
        print("  [!] Không tìm thấy phiếu chờ nhập của Chị Chính / Chị Dung Chay (có thể đã nhập trước đó).")
    for pu in target_purchases:
        pid = pu["id"]
        sup_name = pu.get("supplierName") or pu.get("supplier") or pid
        rec = client._request("POST", "api/purchases/receive", payload={
            "purchase_id": pid,
            "received_date": "2026-12-22",
        })
        print(f"  [+] Receive {sup_name} ({pid}): {rec.get('message')}")
        pay = client._request("POST", "api/purchases/payment", payload={
            "purchase_id": pid,
            "paid_at": "2026-12-22",
        })
        print(f"  [+] Paid {sup_name} ({pid}): {pay.get('message')}")

    # 2. Kiểm tra tồn Chả quế (ID 37)
    print("\n=== 2. Kiểm tra & điều chỉnh tồn Chả quế (ID 37) ===")
    cha_que_stock = get_product_stock(client, 37)
    print(f"  [*] Tồn kho Chả quế hiện tại: {cha_que_stock}")
    if cha_que_stock < 1:
        delta = 1.0 - cha_que_stock
        adj = client._request("POST", "api/adjustments/inventory", payload={
            "reason": "Điều chỉnh tồn Chả quế để xuất đơn Vân F0610 (ngày 22/12)",
            "items": [{"product_id": 37, "quantity_delta": delta}],
        })
        print(f"  [+] Điều chỉnh +{delta} Chả quế (ID 37): {adj.get('message')}")

    # 3. Tạo 8 đơn xuất ngày 2026-12-22 và thanh toán cùng ngày
    print("\n=== 3. Tạo 8 đơn xuất ngày 2026-12-22 & đánh dấu đã thanh toán ===")
    van_id = find_customer_id(customers, ["vân", "f0610"])
    thuy0509_id = find_customer_id(customers, ["thủy", "f0509"]) or find_customer_id(customers, ["thuy", "f0509"])
    ngoc_id = find_customer_id(customers, ["ngọc", "f2412"])

    orders_spec = [
        {
            "label": "Vân F0610 Feliz Homes",
            "payload": {
                "customer_id": van_id,
                "customer_name": "Vân Feliz Homes F0610",
                "document_date": "2026-12-22",
                "note": "Xuất ngày 22/12 (40k chả quế + 12k bánh khúc & bánh bao = 52k)",
                "items": [
                    {"product_id": 118, "quantity": 2, "unit_price": 8000},
                    {"product_id": 117, "quantity": 2, "unit_price": 8000},
                    {"product_id": 37, "quantity": 1, "unit_price": 40000},
                ],
                "discount_amount": 20000,
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Thủy F0509 Feliz Homes",
            "payload": {
                "customer_id": thuy0509_id,
                "customer_name": "Thủy Feliz Homes F0509",
                "document_date": "2026-12-22",
                "note": "Xuất ngày 22/12",
                "items": [
                    {"product_id": 130, "quantity": 5, "unit_price": 12000},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Biếu Ngọc A Di Đà Phật (F2412 Feliz Homes)",
            "payload": {
                "customer_id": ngoc_id,
                "customer_name": "Ngọc A Di Đà Phật - F2412 Feliz Homes",
                "document_date": "2026-12-22",
                "note": "Biếu Ngọc A Di Đà Phật (F2412 Feliz Homes)",
                "items": [
                    {"product_id": 130, "quantity": 5, "unit_price": 0},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Biếu cô Nga",
            "payload": {
                "customer_name": "Cô Nga",
                "document_date": "2026-12-22",
                "note": "Biếu cô Nga",
                "items": [
                    {"product_id": 118, "quantity": 3, "unit_price": 0},
                    {"product_id": 117, "quantity": 5, "unit_price": 0},
                    {"product_id": 120, "quantity": 1, "unit_price": 0},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Biếu ông bà nội & cháu Trâm",
            "payload": {
                "customer_name": "Ông bà nội & cháu Trâm",
                "document_date": "2026-12-22",
                "note": "Biếu ông bà nội 2 bánh giò + cháu Trâm 5 bánh khúc lứt + 5 bánh bao",
                "items": [
                    {"product_id": 120, "quantity": 2, "unit_price": 0},
                    {"product_id": 130, "quantity": 5, "unit_price": 0},
                    {"product_id": 117, "quantity": 5, "unit_price": 0},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Cho cháu Ngân (gia sư tiếng Anh)",
            "payload": {
                "customer_name": "Cháu Ngân (gia sư tiếng Anh)",
                "document_date": "2026-12-22",
                "note": "Cho cháu Ngân (gia sư tiếng Anh)",
                "items": [
                    {"product_id": 118, "quantity": 3, "unit_price": 0},
                    {"product_id": 120, "quantity": 1, "unit_price": 0},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Xuất cho Hằng hoa (ngõ Gốc Đề)",
            "payload": {
                "customer_name": "Hằng hoa (ngõ Gốc Đề)",
                "document_date": "2026-12-22",
                "note": "Xuất cho Hằng hoa (ngõ Gốc Đề) - 40k",
                "items": [
                    {"product_id": 120, "quantity": 3, "unit_price": 15000},
                ],
                "discount_amount": 5000,
                "final_status": "completed",
                "mark_paid": True,
            },
        },
        {
            "label": "Thủy F2416 Feliz Homes",
            "payload": {
                "customer_name": "Thủy F2416 Feliz Homes",
                "document_date": "2026-12-22",
                "note": "Xuất ngày 22/12 (5 bánh khúc tặng)",
                "items": [
                    {"product_id": 117, "quantity": 5, "unit_price": 8000},
                    {"product_id": 118, "quantity": 5, "unit_price": 0},
                ],
                "final_status": "completed",
                "mark_paid": True,
            },
        },
    ]

    for spec in orders_spec:
        res = client._request("POST", "api/orders/quick-create", payload=spec["payload"])
        cart = res.get("cart") or {}
        cart_id = cart.get("id") or ""
        order_code = (res.get("order") or {}).get("order_code") or cart_id
        # Đảm bảo ngày thanh toán là 2026-12-22
        if cart_id:
            client._request("POST", "api/carts/payment", payload={
                "cart_id": cart_id,
                "payment_status": "paid",
                "paid_at": "2026-12-22",
            })
        print(f"  [+] {spec['label']}: {order_code} | status={cart.get('status')} | paid_at=2026-12-22")

    # 4. Điều chỉnh tồn nhà dùng hết Bánh khúc (ID 118) và Bánh bao (ID 117)
    print("\n=== 4. Điều chỉnh tồn nhà dùng hết Bánh khúc & Bánh bao ===")
    bk_stock = get_product_stock(client, 118)
    if bk_stock > 0:
        adj_bk = client._request("POST", "api/adjustments/inventory", payload={
            "reason": "Nhà dùng hết bánh khúc (ngày 22/12)",
            "items": [{"product_id": 118, "quantity_delta": -bk_stock}],
        })
        print(f"  [+] Điều chỉnh -{bk_stock} Bánh khúc (ID 118): {adj_bk.get('message')}")
    else:
        print(f"  [*] Bánh khúc (ID 118) tồn = {bk_stock}, không cần điều chỉnh.")

    bb_stock = get_product_stock(client, 117)
    if bb_stock > 0:
        adj_bb = client._request("POST", "api/adjustments/inventory", payload={
            "reason": "Nhà dùng hết bánh bao (thắp hương, ngày 22/12)",
            "items": [{"product_id": 117, "quantity_delta": -bb_stock}],
        })
        print(f"  [+] Điều chỉnh -{bb_stock} Bánh bao (ID 117): {adj_bb.get('message')}")
    else:
        print(f"  [*] Bánh bao (ID 117) tồn = {bb_stock}, không cần điều chỉnh.")

    print("\n[+] HOÀN TẤT TOÀN BỘ BATCH NGÀY 22/12!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

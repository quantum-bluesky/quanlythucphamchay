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
    history = client.get_product_history(product_id)
    txs = history.get("transactions") or []
    if txs:
        return float(txs[-1].get("stock_after", 0) or 0)
    # Fallback: tính tổng từ state nếu chưa có transaction
    return 0.0


def main() -> int:
    client = RemoteStoreClient()
    client.login()
    print(f"[*] Kết nối thành công tới: {client.base_url}")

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

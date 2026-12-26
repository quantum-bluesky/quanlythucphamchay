#!/usr/bin/env python3
"""
Bộ kiểm chứng tổng hợp 1 lần cho bản release v4.2.0 - v4.5.0 trên Staging:
- Kiểm tra status, version, công nợ (/api/reports/debts), chi phí (/api/expenses),
  lãi ròng (/api/reports/net-profit), cảnh báo HSD (/api/inventory/expiring-batches),
  mẫu bill Zalo (/api/orders/<id>/zalo-bill), và tạo/xóa thử 1 khoản chi phí rồi dọn sạch.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from remote_ops import RemoteStoreClient


def main() -> int:
    stg = RemoteStoreClient(target_env="staging")
    stg.login()
    st = stg.get_status()
    print(f"[1/6] Status Staging: {st.get('app', {}).get('name')} (config v{st.get('app', {}).get('version')})")

    debts = stg._request("GET", "api/reports/debts")
    assert "customer_debts" in debts and "supplier_debts" in debts
    print(f"[2/6] /api/reports/debts OK: phải thu={debts['total_receivable']:,.0f}đ, phải trả={debts['total_payable']:,.0f}đ")

    exp_created = stg._request("POST", "api/expenses", payload={
        "category": "ship",
        "amount": 1000,
        "expense_date": "2026-12-26",
        "note": "__verify_v450_smoke__",
    })
    exp_id = exp_created["expense"]["id"]
    netp = stg._request("GET", "api/reports/net-profit?date_from=2026-12-26&date_to=2026-12-26")
    assert netp["total_expenses"] >= 1000
    stg._request("DELETE", f"api/expenses/{exp_id}")
    print(f"[3/6] /api/expenses (POST/DELETE) & /api/reports/net-profit OK (cleaned {exp_id})")

    exp_b = stg._request("GET", "api/inventory/expiring-batches?within_days=7")
    assert "expired" in exp_b and "expiring_soon" in exp_b
    print(f"[4/6] /api/inventory/expiring-batches OK: total_alerts={exp_b['total_alerts']} (expired={len(exp_b['expired'])}, soon={len(exp_b['expiring_soon'])})")

    state = stg._request("GET", "api/state")
    sample_cart = next((c for c in (state.get("carts") or []) if c.get("status") == "completed"), None)
    assert sample_cart is not None, "Không tìm thấy đơn completed mẫu trên Staging"
    bill = stg._request("GET", f"api/orders/{sample_cart['id']}/zalo-bill")
    assert "bill_text" in bill and bill["order_code"]
    print(f"[5/6] /api/orders/<id>/zalo-bill OK: {bill['order_code']} ({bill['total_amount']:,.0f}đ)")

    recs = stg._request("GET", "api/admin/export/products?format=json").get("records", [])
    bad_imgs = [r for r in recs if any("[" in str(x) for x in (r.get("images") or []))]
    assert len(bad_imgs) == 0, f"Phát hiện {len(bad_imgs)} sản phẩm lỗi URL ảnh!"
    print(f"[6/6] Product images clean check OK ({len(recs)} products, 0 malformed URLs)")

    print("\n[+] TẤT CẢ 6/6 BƯỚC VERIFY RELEASE v4.5.0 TRÊN STAGING ĐỀU ĐẠT!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

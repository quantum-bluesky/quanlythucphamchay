const { test, expect } = require("@playwright/test");
const {
  attachRuntimeTracking,
  autoLoginAdmin,
  expectNoRuntimeErrors,
  switchMenu,
} = require("./support/ui");

const ADMIN_CREDENTIALS = {
  username: "masteradmin",
  password: "admin12345",
};

test.describe.configure({ timeout: 120000 });

async function loginAdminApi(request) {
  const response = await request.post("./api/session/login", {
    data: ADMIN_CREDENTIALS,
  });
  expect(response.ok()).toBeTruthy();
  const adminRes = await request.post("./api/admin/login", {
    data: ADMIN_CREDENTIALS,
  });
  expect(adminRes.ok()).toBeTruthy();
  return response.headers()["set-cookie"]?.split(";")[0] || "";
}

test.describe("IT-REL-450: Release v4.2.0 - v4.5.0 Integration & UI Suite", () => {
  test("UI: màn Tồn kho hiển thị Loại phiếu và Ngày chứng từ điều chỉnh (#186)", async ({ page, request }) => {
    const tracker = attachRuntimeTracking(page);
    await page.goto(process.env.TEST_ADMIN_PATH || "admin");
    await page.waitForLoadState("networkidle");
    await autoLoginAdmin(page, request);
    await page.reload({ waitUntil: "networkidle" });
    await switchMenu(page, "inventory");

    await page.locator('[data-inventory-tab="adjustment"]').click();
    await expect(page.locator("#inventoryReceiptTypeSelect")).toBeVisible();
    await expect(page.locator("#inventoryReceiptDateInput")).toBeVisible();

    await page.locator("#inventoryReceiptTypeSelect").selectOption("internal_use");
    await expect(page.locator("#inventoryReceiptTypeSelect")).toHaveValue("internal_use");
    await page.locator("#inventoryReceiptDateInput").fill("2026-12-22");
    await expect(page.locator("#inventoryReceiptDateInput")).toHaveValue("2026-12-22");

    expectNoRuntimeErrors(tracker);
  });

  test("API E2E: luồng đầy đủ Issues #186-#189 (biếu 0đ, ngày điều chỉnh, trả từng phần, sửa KH, Zalo bill, chi phí, HSD, kiểm kê)", async ({ request }) => {
    await loginAdminApi(request);
    const headers = {};
    const suffix = Date.now();

    // 1. Tạo sản phẩm test & import unit_conversions + images list (#189 + image fix)
    const createProdRes = await request.post("./api/products", {
      headers,
      data: {
        name: `Sản phẩm Release 450 ${suffix}`,
        category: "Đồ chay",
        unit: "Cái",
        price: 10000,
        sale_price: 15000,
        low_stock_threshold: 5,
      },
    });
    expect(createProdRes.ok()).toBeTruthy();
    const prod = (await createProdRes.json()).product;

    const impRes = await request.post("./api/admin/import/products", {
      headers,
      data: {
        format: "json",
        records: [
          {
            name: prod.name,
            category: "Đồ chay",
            unit: "Cái",
            price: 10000,
            sale_price: 15000,
            images: ["/images/products/test450.jpg"],
            unit_conversions: [
              { from_unit: "Set", conversion_factor: 6, price: 55000, sale_price: 80000 },
            ],
          },
        ],
      },
    });
    expect(impRes.ok()).toBeTruthy();

    // 2. Nhập lô sắp hết hạn qua điều chỉnh (#186 & #189)
    const soonDate = new Date(Date.now() + 3 * 86400000).toISOString().slice(0, 10);
    const adjInRes = await request.post("./api/adjustments/inventory", {
      headers,
      data: {
        adjustment_type: "inventory_adjustment",
        document_date: "2026-12-22",
        reason: "Nạp lô test 450",
        items: [{ product_id: prod.id, quantity_delta: 20, batch_code: `LOT-${suffix}`, expiry_date: soonDate }],
      },
    });
    expect(adjInRes.ok()).toBeTruthy();

    // Kiểm tra cảnh báo HSD (#189)
    const expRes = await request.get("./api/inventory/expiring-batches?within_days=7", { headers });
    if (!expRes.ok()) {
      throw new Error(`expiring-batches failed ${expRes.status()}: ${await expRes.text()}`);
    }
    const expJson = await expRes.json();
    expect(expJson.expiring_soon.some((b) => b.batch_code === `LOT-${suffix}`)).toBeTruthy();

    // 3. Xuất biếu 0đ (#186) & xuất bán trả từng phần (#187)
    const giftRes = await request.post("./api/orders/quick-create", {
      headers,
      data: {
        customer_name: `Khách Biếu ${suffix}`,
        document_date: "2026-12-22",
        allow_zero_price: true,
        items: [{ product_id: prod.id, quantity: 2, unit_price: 0, is_gift: true }],
        final_status: "completed",
        mark_paid: true,
      },
    });
    expect(giftRes.ok()).toBeTruthy();
    const giftCart = (await giftRes.json()).cart;
    expect(giftCart.items[0].unitPrice).toBe(0);

    const saleRes = await request.post("./api/orders/quick-create", {
      headers,
      data: {
        customer_name: `Khách Nợ ${suffix}`,
        document_date: "2026-12-22",
        items: [{ product_id: prod.id, quantity: 4, unit_price: 15000 }],
        final_status: "completed",
        mark_paid: false,
      },
    });
    expect(saleRes.ok()).toBeTruthy();
    const saleCart = (await saleRes.json()).cart;

    // Thanh toán từng phần 25,000 / 60,000 (#187)
    const payPartRes = await request.post("./api/carts/payment", {
      headers,
      data: { cart_id: saleCart.id, payment_status: "partial", paid_amount: 25000, paid_at: "2026-12-22" },
    });
    expect(payPartRes.ok()).toBeTruthy();
    expect((await payPartRes.json()).cart.paymentStatus).toBe("partial");

    // Tổng hợp công nợ (#187)
    const debtsRes = await request.get("./api/reports/debts", { headers });
    expect(debtsRes.ok()).toBeTruthy();
    const debtsJson = await debtsRes.json();
    const custDebt = debtsJson.customer_debts.find((d) => d.customer_name === `Khách Nợ ${suffix}`);
    expect(custDebt).toBeTruthy();
    expect(custDebt.remaining_amount).toBe(35000);

    // Sửa nhanh khách hàng (#187)
    const updCustRes = await request.put(`./api/customers/${encodeURIComponent(saleCart.customerId)}`, {
      headers,
      data: { address: "ngõ 44 Bùi Ngọc Dương", phone: "0988000111" },
    });
    expect(updCustRes.ok()).toBeTruthy();
    expect((await updCustRes.json()).customer.address).toBe("ngõ 44 Bùi Ngọc Dương");

    // Zalo bill & Chi phí vận hành (#188)
    const billRes = await request.get(`./api/orders/${encodeURIComponent(saleCart.id)}/zalo-bill`, { headers });
    expect(billRes.ok()).toBeTruthy();
    const billJson = await billRes.json();
    expect(billJson.bill_text).toContain("Còn lại: 35,000đ");

    const expCreateRes = await request.post("./api/expenses", {
      headers,
      data: { category: "ship", amount: 12000, expense_date: "2026-12-22", note: "Ship test" },
    });
    expect(expCreateRes.ok()).toBeTruthy();
    const expenseId = (await expCreateRes.json()).expense.id;

    const netProfitRes = await request.get("./api/reports/net-profit?date_from=2026-12-22&date_to=2026-12-22", { headers });
    expect(netProfitRes.ok()).toBeTruthy();
    expect((await netProfitRes.json()).total_expenses).toBeGreaterThanOrEqual(12000);

    const expDelRes = await request.delete(`./api/expenses/${encodeURIComponent(expenseId)}`, { headers });
    expect(expDelRes.ok()).toBeTruthy();

    // Kiểm kê theo đợt (#189): tồn hiện tại 14 -> thực tế 10 -> tự trừ -4
    const stocktakeRes = await request.post("./api/inventory/stocktake", {
      headers,
      data: {
        reason: "Kiểm kê release 450",
        document_date: "2026-12-22",
        items: [{ product_id: prod.id, actual_quantity: 10 }],
      },
    });
    expect(stocktakeRes.ok()).toBeTruthy();
    const stJson = await stocktakeRes.json();
    expect(stJson.skipped_all).toBeFalsy();
    expect(stJson.receipt.total_out_quantity).toBe(4);
  });
});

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

test.describe.configure({ timeout: 90000 });

test("IT-PAY-03: UI thanh toán từng phần và bảng tổng hợp công nợ (#193)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  const prodRes = await request.post("./api/products", {
    data: {
      name: "Chả quế công nợ #193",
      category: "Món chay",
      unit: "túi",
      price: 40000,
      salePrice: 60000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const productId = (await prodRes.json()).product.id;

  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed tồn test công nợ #193",
      items: [{ product_id: productId, quantity_delta: 10 }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  const orderRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách Công Nợ #193",
      items: [{ product_id: productId, quantity: 1, unit_price: 60000 }],
      final_status: "completed",
      mark_paid: false,
    },
  });
  expect(orderRes.ok()).toBeTruthy();

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "payments");

  const card = page.locator("#paymentDocumentList .payment-document-card", { hasText: "Khách Công Nợ #193" });
  await expect(card).toBeVisible();
  await card.locator('[data-payment-list-action="select"]').click();

  // Nhập số tiền trả một phần 20,000đ và bấm Lưu trả một phần
  await page.locator('#paymentDetailPanel [data-payment-form-field="paidAmount"]').fill("20000");
  await page.locator('#paymentDetailPanel [data-payment-form-field="paymentMethod"]').selectOption("cash");
  await page.locator('#paymentDetailPanel [data-payment-action="save-partial"]').click();

  await expect(page.locator("#paymentDetailPanel")).toContainText("Trả một phần");
  await expect(page.locator("#paymentDetailPanel")).toContainText("40.000");
  await expect(card).toContainText("20.000");

  // Mở bảng Tổng hợp công nợ và kiểm tra Khách Công Nợ #193 còn nợ 40,000đ
  await page.locator("#paymentDebtsToggleButton").click();
  await expect(page.locator("#paymentDebtsBody")).toBeVisible();
  await expect(page.locator("#paymentDebtsBody")).toContainText("Khách Công Nợ #193");
  await expect(page.locator("#paymentDebtsBody")).toContainText("40.000");

  expectNoRuntimeErrors(tracker);
});

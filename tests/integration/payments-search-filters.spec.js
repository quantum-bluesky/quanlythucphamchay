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

test("IT-PAY-02: Lọc và tìm kiếm thông tin thanh toán theo nhiều điều kiện (#190)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  const prodRes = await request.post("./api/products", {
    data: {
      name: "Chả cốm tìm kiếm #190",
      category: "Món chay",
      unit: "túi",
      price: 20000,
      salePrice: 30000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const productId = (await prodRes.json()).product.id;

  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed tồn test thanh toán #190",
      items: [{ product_id: productId, quantity_delta: 20 }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  // Đơn 1: Thanh toán đủ bằng Chuyển khoản ngày 2026-12-20
  const paidRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách CK Đủ #190",
      document_date: "2026-12-20",
      items: [{ product_id: productId, quantity: 2, unit_price: 30000 }],
      final_status: "completed",
      mark_paid: true,
      payment_method: "bank_transfer",
      payment_note: "Techcombank CK",
    },
  });
  expect(paidRes.ok()).toBeTruthy();

  // Đơn 2: Thanh toán một phần bằng Tiền mặt ngày 2026-12-22
  const partOrderRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách Trả Góp #190",
      document_date: "2026-12-22",
      items: [{ product_id: productId, quantity: 2, unit_price: 30000 }],
      final_status: "completed",
      mark_paid: false,
    },
  });
  expect(partOrderRes.ok()).toBeTruthy();
  const partCartId = (await partOrderRes.json()).cart.id;

  const partPayRes = await request.post("./api/carts/payment", {
    data: {
      cart_id: partCartId,
      payment_status: "partial",
      paid_amount: 25000,
      paid_at: "2026-12-22",
      payment_method: "cash",
      payment_note: "Đặt cọc tiền mặt",
    },
  });
  expect(partPayRes.ok()).toBeTruthy();

  // Đơn 3: Chưa thanh toán, chưa chọn phương thức, ngày 2026-12-25
  const unpaidRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách Chưa Trả #190",
      document_date: "2026-12-25",
      items: [{ product_id: productId, quantity: 1, unit_price: 30000 }],
      final_status: "completed",
      mark_paid: false,
    },
  });
  expect(unpaidRes.ok()).toBeTruthy();

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "payments");

  const paidCard = page.locator("#paymentDocumentList .payment-document-card", { hasText: "Khách CK Đủ #190" });
  const partialCard = page.locator("#paymentDocumentList .payment-document-card", { hasText: "Khách Trả Góp #190" });
  const unpaidCard = page.locator("#paymentDocumentList .payment-document-card", { hasText: "Khách Chưa Trả #190" });

  // Mặc định là Chưa thanh toán -> thấy partialCard & unpaidCard, ẩn paidCard
  await expect(partialCard).toBeVisible();
  await expect(partialCard).toContainText("25.000");
  await expect(unpaidCard).toBeVisible();
  await expect(paidCard).toBeHidden();

  // Lọc trạng thái: Thanh toán một phần
  await page.locator("#paymentFilterSelect").selectOption("partial");
  await expect(partialCard).toBeVisible();
  await expect(unpaidCard).toBeHidden();

  // Lọc trạng thái: Tất cả + Phương thức: Chuyển khoản
  await page.locator("#paymentFilterSelect").selectOption("all");
  await page.locator("#paymentMethodFilter").selectOption("bank_transfer");
  await expect(paidCard).toBeVisible();
  await expect(partialCard).toBeHidden();
  await expect(unpaidCard).toBeHidden();

  // Lọc Phương thức: Tất cả + Khoảng ngày 2026-12-21 -> 2026-12-23 (chỉ còn partialCard)
  await page.locator("#paymentMethodFilter").selectOption("all");
  await page.locator("#paymentDateFrom").fill("2026-12-21");
  await page.locator("#paymentDateTo").fill("2026-12-23");
  await expect(partialCard).toBeVisible();
  await expect(paidCard).toBeHidden();
  await expect(unpaidCard).toBeHidden();

  // Đặt lại bộ lọc -> về mặc định Chưa thanh toán
  await page.locator("#paymentResetFiltersButton").click();
  await expect(page.locator("#paymentFilterSelect")).toHaveValue("unpaid");
  await expect(page.locator("#paymentMethodFilter")).toHaveValue("all");
  await expect(page.locator("#paymentDateFrom")).toHaveValue("");
  await expect(page.locator("#paymentDateTo")).toHaveValue("");
  await expect(unpaidCard).toBeVisible();
  await expect(partialCard).toBeVisible();

  expectNoRuntimeErrors(tracker);
});

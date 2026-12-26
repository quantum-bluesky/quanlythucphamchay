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

test("IT-ORD-10: Phân biệt nhanh đơn online và đơn nhập ở hệ thống (#190)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  // Lấy 1 sản phẩm public để tạo đơn online và 1 đơn hệ thống
  const prodRes = await request.post("./api/products", {
    data: {
      name: "Món test nguồn đơn #190",
      category: "Món chay",
      unit: "túi",
      price: 20000,
      salePrice: 30000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const prodJson = await prodRes.json();
  const productId = prodJson.product.id;

  // 1. Tạo đơn online qua public API
  const onlineRes = await request.post("./api/public/orders", {
    data: {
      customer_name: "Khách Online #190",
      customer_phone: "0901900190",
      zalo_id: "issue190-zalo",
      ship_address: "Hà Nội",
      items: [{ product_id: productId, quantity: 1 }],
    },
  });
  expect(onlineRes.ok()).toBeTruthy();

  // 2. Nạp tồn & tạo đơn nhập tại hệ thống (/api/orders/quick-create)
  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed tồn test #190",
      items: [{ product_id: productId, quantity_delta: 10 }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  const systemRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách Hệ Thống #190",
      final_status: "committed",
      items: [{ product_id: productId, quantity: 1, unit_price: 30000 }],
    },
  });
  expect(systemRes.ok()).toBeTruthy();

  // Mở UI màn Đơn hàng
  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "orders");

  const onlineCard = page.locator("#cartQueueList .cart-queue-item", { hasText: "Khách Online #190" });
  const systemCard = page.locator("#cartQueueList .cart-queue-item", { hasText: "Khách Hệ Thống #190" });

  await expect(onlineCard).toBeVisible();
  await expect(systemCard).toBeVisible();
  await expect(onlineCard.locator(".order-source-badge")).toHaveText("Online");
  await expect(systemCard.locator(".order-source-badge")).toHaveText("Hệ thống");

  // Kiểm tra lọc Đơn online
  await page.locator("#orderSourceFilter").selectOption("online");
  await expect(onlineCard).toBeVisible();
  await expect(systemCard).toBeHidden();

  // Kiểm tra lọc Đơn hệ thống
  await page.locator("#orderSourceFilter").selectOption("system");
  await expect(systemCard).toBeVisible();
  await expect(onlineCard).toBeHidden();

  // Quay lại Tất cả nguồn và mở Detail để kiểm tra row Nguồn đơn
  await page.locator("#orderSourceFilter").selectOption("all");
  await expect(onlineCard).toBeVisible();
  await onlineCard.locator('[data-queue-action="toggle-detail"]').click();
  await expect(page.locator("#orderDetailPanel")).toContainText("Online");
  await page.locator("#orderDetailPanel button", { hasText: "Mở detail" }).click();
  await expect(page.locator("#orderDetailPanel")).toContainText("Đơn online");

  expectNoRuntimeErrors(tracker);
});

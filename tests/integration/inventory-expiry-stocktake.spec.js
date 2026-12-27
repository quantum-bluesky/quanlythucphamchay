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

test("IT-INV-04: UI Cảnh báo HSD và Phiếu kiểm kê theo đợt (#195)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  const prodRes = await request.post("./api/products", {
    data: {
      name: "Đậu hũ kiểm kê #195",
      category: "Món chay",
      unit: "bìa",
      price: 10000,
      salePrice: 15000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const productId = (await prodRes.json()).product.id;

  const soonDate = new Date(Date.now() + 2 * 86400000).toISOString().slice(0, 10);
  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed lô sắp hết hạn #195",
      items: [{ product_id: productId, quantity_delta: 10, batch_code: "LOT-HSD-195", expiry_date: soonDate }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "inventory");

  // 1. Mở tab Hạn sử dụng (tự động tải và hiện cảnh báo HSD)
  await page.locator('[data-inventory-tab="expiry"]').click();
  await expect(page.locator("#expiringBatchesBody")).toBeVisible();
  await expect(page.locator("#expiringBatchesBody")).toContainText("Đậu hũ kiểm kê #195");
  await expect(page.locator("#expiringBatchesBody")).toContainText("LOT-HSD-195");

  // 2. Mở tab Kiểm kê kho theo đợt và lưu kiểm kê thực tế = 8
  await page.locator('[data-inventory-tab="stocktake"]').click();
  await expect(page.locator("#stocktakeBody")).toBeVisible();
  await page.locator('#productOptions option[value="Đậu hũ kiểm kê #195"]').waitFor({ state: "attached", timeout: 15000 });
  await page.locator("#stocktakeProductInput").fill("Đậu hũ kiểm kê #195");
  await page.locator("#stocktakeActualQtyInput").fill("8");
  await page.locator("#stocktakeAddItemButton").click();
  await expect(page.locator("#stocktakeItemsList")).toContainText("8");

  await page.locator("#stocktakeNoteInput").fill("Kiểm kê #195");
  await page.locator("#stocktakeSubmitButton").click();
  await expect(page.locator("#stocktakeItemsList")).toContainText("Chưa có dòng kiểm kê nào");

  expectNoRuntimeErrors(tracker);
});

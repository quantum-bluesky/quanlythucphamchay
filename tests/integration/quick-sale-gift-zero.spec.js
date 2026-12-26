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

test("IT-QUICK-08: UI xuất biếu/tặng 0đ ở Xử lý nhanh xuất hàng (#191)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  const prodRes = await request.post("./api/products", {
    data: {
      name: "Bánh giò biếu 0đ #191",
      category: "Món chay",
      unit: "cái",
      price: 15000,
      salePrice: 25000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const productId = (await prodRes.json()).product.id;

  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed tồn test biếu 0đ #191",
      items: [{ product_id: productId, quantity_delta: 10 }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "create-order");

  // Mở rộng Xử lý nhanh xuất hàng
  await page.locator('#quickSalePanel [data-quick-sale-action="toggle-panel"]').click();
  await page.locator('#productOptions option[value="Bánh giò biếu 0đ #191"]').waitFor({ state: "attached", timeout: 15000 });
  await page.locator("#quickSaleGiftInput").check();
  await expect(page.locator("#quickSaleUnitPriceInput")).toHaveValue("0");
  await page.locator("#quickSaleCustomerInput").fill("Khách Biếu #191");
  await page.locator("#quickSaleProductInput").fill("Bánh giò biếu 0đ #191");

  await page.locator('#quickSalePanel [data-quick-sale-action="add-item"]').click();
  await expect(page.locator("#quickSalePanel")).toContainText("Biếu 0đ");

  await page.locator('#quickSalePanel [data-quick-sale-action="submit"]').click();
  await expect(page.locator("#quickSalePanel .quick-doc-result")).toContainText("0");

  expectNoRuntimeErrors(tracker);
});

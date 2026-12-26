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

test("IT-ORD-11: Nút Bill Zalo gọi /api/orders/<id>/zalo-bill và copy thành công (#192)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await request.post("./api/session/login", { data: ADMIN_CREDENTIALS });
  await request.post("./api/admin/login", { data: ADMIN_CREDENTIALS });

  const prodRes = await request.post("./api/products", {
    data: {
      name: "Giò lụa Bill Zalo #192",
      category: "Món chay",
      unit: "kg",
      price: 50000,
      salePrice: 80000,
      isPublic: true,
    },
  });
  expect(prodRes.ok()).toBeTruthy();
  const productId = (await prodRes.json()).product.id;

  const adjRes = await request.post("./api/adjustments/inventory", {
    data: {
      adjustment_type: "inventory_adjustment",
      reason: "Seed tồn test Bill Zalo #192",
      items: [{ product_id: productId, quantity_delta: 10 }],
    },
  });
  expect(adjRes.ok()).toBeTruthy();

  const orderRes = await request.post("./api/orders/quick-create", {
    data: {
      customer_name: "Khách Bill Zalo #192",
      items: [{ product_id: productId, quantity: 1, unit_price: 80000 }],
      final_status: "committed",
    },
  });
  expect(orderRes.ok()).toBeTruthy();
  const cartId = (await orderRes.json()).cart.id;

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "orders");

  const card = page.locator("#cartQueueList .cart-queue-item", { hasText: "Khách Bill Zalo #192" });
  await expect(card).toBeVisible();
  const zaloBtn = card.locator('[data-queue-action="zalo-bill"]');
  await expect(zaloBtn).toBeVisible();

  const billPromise = page.waitForResponse((res) => res.url().includes(`/api/orders/${cartId}/zalo-bill`) && res.status() === 200);
  await zaloBtn.click();
  const billRes = await billPromise;
  const billJson = await billRes.json();
  expect(billJson.bill_text).toContain("Khách Bill Zalo #192");

  // Kiểm tra nút Bill Zalo cũng có trong Detail
  await card.locator('[data-queue-action="toggle-detail"]').click();
  await expect(page.locator('#orderDetailPanel [data-order-detail-action="zalo-bill"]')).toBeVisible();

  expectNoRuntimeErrors(tracker);
});

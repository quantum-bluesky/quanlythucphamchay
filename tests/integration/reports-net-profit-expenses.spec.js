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

test("IT-REP-02: UI quản lý Chi phí vận hành và Báo cáo Lãi ròng (#194)", async ({ page, request }) => {
  const tracker = attachRuntimeTracking(page);

  await page.goto(process.env.TEST_ADMIN_PATH || "admin");
  await page.waitForLoadState("networkidle");
  await autoLoginAdmin(page, request);
  await page.reload({ waitUntil: "networkidle" });
  await switchMenu(page, "reports");

  const today = new Date().toISOString().slice(0, 10);
  await page.locator("#expenseDateInput").fill(today);
  await page.locator("#expenseCategoryInput").selectOption("ship");
  await page.locator("#expenseAmountInput").fill("45000");
  await page.locator("#expenseNoteInput").fill("Giao hàng chay #194");
  await page.locator('#expenseForm button[type="submit"]').click();

  await expect(page.locator("#reportExpenseList")).toContainText("Ship / Vận chuyển");
  await expect(page.locator("#reportExpenseList")).toContainText("Giao hàng chay #194");
  await expect(page.locator("#reportExpenseList")).toContainText("45.000");
  await expect(page.locator("#reportNetProfitSummary")).toContainText("45.000");

  // Xóa chi phí vừa tạo
  await page.locator('#reportExpenseList [data-delete-expense-id]').first().click();
  await expect(page.locator("#reportExpenseList")).not.toContainText("Giao hàng chay #194");

  expectNoRuntimeErrors(tracker);
});

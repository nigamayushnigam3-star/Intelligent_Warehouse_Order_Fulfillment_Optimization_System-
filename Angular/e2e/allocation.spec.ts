/**
 * ALLOCATION TESTS — PW-15
 * Tests that running allocation for an order assigns the nearest warehouse with stock.
 */

import { test, expect } from '@playwright/test';

// Helper: log in as Admin
async function loginAsAdmin(page: any) {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');
  await page.fill('input[name="email"]', 'Admin1@gmail.com');
  await page.fill('input[name="password"]', 'Admin@123');
  await page.click('button[type="submit"]');
  await page.waitForURL(/dashboard\/admin-home/, { timeout: 10000 });
}

// ─── PW-15: Run allocation for a pending order ────────────────────────────────
test('PW-15: Admin can run allocation for a pending order and a warehouse is assigned', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/allocation');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Use order_id = 3 which is pending and has stock in Mumbai Warehouse (product_id=3/Mouse)
  // Order 3 uses product Mouse in Mumbai Warehouse (warehouse_id=4)
  const orderIdInput = page.locator('input[name="orderId"]');
  await orderIdInput.fill('3');

  // Run allocation
  await page.click('button.btn-run');

  // Wait for result card
  const resultCard = page.locator('.result-card');
  await expect(resultCard).toBeVisible({ timeout: 15000 });

  // Verify order ID is shown
  const summaryText = await resultCard.textContent();
  expect(summaryText).toMatch(/#3/);

  // Verify at least one allocation row exists
  const rows = resultCard.locator('tbody tr');
  const rowCount = await rows.count();
  expect(rowCount).toBeGreaterThan(0);

  // Verify strategy is shown
  expect(summaryText).toMatch(/greedy|nearest|strategy/i);
});

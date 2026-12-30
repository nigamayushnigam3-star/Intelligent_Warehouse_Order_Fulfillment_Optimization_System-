/**
 * REPORTS TESTS — PW-23
 * Tests that the Admin dashboard shows operational data (order and inventory stats).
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

// ─── PW-23: Admin dashboard shows operational stats ──────────────────────────
test('PW-23: Admin home dashboard shows stats cards', async ({ page }) => {
  await loginAsAdmin(page);

  await page.waitForSelector('.stats-grid', { timeout: 8000 });

  // Stats cards should be visible
  const statCards = page.locator('.stat-card');
  const count = await statCards.count();
  expect(count).toBeGreaterThan(0);

  // Stat labels should be present (Warehouses, Staff Members, Products, Total Orders)
  const statLabels = await page.locator('.stat-label').allTextContents();
  expect(statLabels.length).toBeGreaterThan(0);
  // Verify known labels exist
  const labelsStr = statLabels.join(' ');
  expect(labelsStr).toMatch(/Warehouses|Staff|Products|Orders/i);

  // Quick actions should be visible
  const actionCards = page.locator('.action-card');
  const actionCount = await actionCards.count();
  expect(actionCount).toBeGreaterThan(0);
});

test('PW-23b: Inventory page shows summary stats (totals)', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/inventory');
  await page.waitForSelector('.summary-grid', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Summary cards show total records, available stock, reserved stock
  const summaryCards = page.locator('.summary-card');
  const count = await summaryCards.count();
  expect(count).toBe(3);

  // Total records should be > 0
  const totalRecordsText = await page.locator('.summary-card:nth-child(1) h2').textContent();
  const totalRecords = parseInt(totalRecordsText?.trim() || '0', 10);
  expect(totalRecords).toBeGreaterThan(0);

  // Available stock should be > 0
  const totalAvailableText = await page.locator('.summary-card:nth-child(2) h2').textContent();
  const totalAvailable = parseInt(totalAvailableText?.trim() || '0', 10);
  expect(totalAvailable).toBeGreaterThan(0);
});

test('PW-23c: Orders page shows complete order list for Admin', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/orders');
  await page.waitForSelector('.list-card', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Admin should see all orders (more than customer's own orders)
  const rows = page.locator('.list-card table tbody tr');
  const count = await rows.count();
  expect(count).toBeGreaterThan(5); // Admin sees all 33+ orders

  // Different status types should appear
  const tableText = await page.locator('.list-card').textContent();
  // At least some statuses should be present
  expect(tableText).toMatch(/pending|delivered|confirmed|shipped/i);
});

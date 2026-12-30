/**
 * INVENTORY TESTS — PW-08, PW-09, PW-10
 * Tests adding stock, rejecting negative stock, and inventory listing/filtering.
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

// ─── PW-08: Add product stock ─────────────────────────────────────────────────
test('PW-08: Admin can add stock for a product and quantity updates', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/inventory');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Note the current total available from summary card before add
  const beforeText = await page.locator('.summary-card:nth-child(2) h2').textContent();
  const before = parseInt(beforeText?.trim() || '0', 10);

  // Click Add Stock button
  await page.click('button.add-button');
  await page.waitForSelector('.form-card', { timeout: 5000 });

  // warehouse_id = 2 (Delhi Warehouse), product_id = 2 (Laptop)
  await page.fill('input[name="warehouse_id"]', '2');
  await page.fill('input[name="product_id"]', '2');
  await page.fill('input[name="quantity"]', '5');

  // Submit
  await page.click('button.save-button');

  // Form should close and table should refresh
  await page.waitForSelector('.form-card', { state: 'hidden', timeout: 8000 });

  // Verify total available increased
  const afterText = await page.locator('.summary-card:nth-child(2) h2').textContent();
  const after = parseInt(afterText?.trim() || '0', 10);
  expect(after).toBeGreaterThanOrEqual(before + 5);
});

// ─── PW-09: Reject negative/zero stock ───────────────────────────────────────
test('PW-09: Submitting quantity below min=1 is blocked by HTML validation', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/inventory');
  await page.waitForSelector('h1', { timeout: 8000 });

  await page.click('button.add-button');
  await page.waitForSelector('.form-card', { timeout: 5000 });

  await page.fill('input[name="warehouse_id"]', '2');
  await page.fill('input[name="product_id"]', '2');

  // Enter a negative quantity
  const qtyInput = page.locator('input[name="quantity"]');
  await qtyInput.fill('-10');

  // Try to submit
  await page.click('button.save-button');

  // The HTML input min="1" should prevent submission, so form stays visible
  // OR the UI shows an error. Either way, the form should still be on-screen
  // because a negative quantity is invalid.
  const formCard = page.locator('.form-card');
  
  // Check if browser's native validation kicks in (input is invalid)
  const isValid = await qtyInput.evaluate((el: HTMLInputElement) => el.checkValidity());
  expect(isValid).toBe(false);
  
  // Form should still be visible (not submitted successfully)
  await expect(formCard).toBeVisible();
});

// ─── PW-10: Inventory listing ─────────────────────────────────────────────────
test('PW-10: Inventory page loads and displays product records', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/inventory');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Wait for data to load (no loading spinner)
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Table should have rows
  const rows = page.locator('.table-card table tbody tr');
  const count = await rows.count();
  expect(count).toBeGreaterThan(0);

  // Summary cards should show non-zero totals
  const totalRecords = await page.locator('.summary-card:nth-child(1) h2').textContent();
  expect(parseInt(totalRecords?.trim() || '0', 10)).toBeGreaterThan(0);

  // Verify known products appear in table
  const tableText = await page.locator('.table-card').textContent();
  expect(tableText).toMatch(/Laptop|Mouse|CPU/);
});

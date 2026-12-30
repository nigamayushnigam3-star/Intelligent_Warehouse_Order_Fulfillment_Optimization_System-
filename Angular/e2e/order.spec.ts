/**
 * ORDER TESTS — PW-11, PW-12, PW-13, PW-14
 * Tests order creation, stock validation, idempotency, and status progression.
 */

import { test, expect } from '@playwright/test';

// Helper: log in as Customer
async function loginAsCustomer(page: any) {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');
  await page.fill('input[name="email"]', 'customer@gmail.com');
  await page.fill('input[name="password"]', 'Customer@123');
  await page.click('button[type="submit"]');
  await page.waitForURL(/dashboard\/customer-home/, { timeout: 10000 });
}

// Helper: log in as Admin
async function loginAsAdmin(page: any) {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');
  await page.fill('input[name="email"]', 'Admin1@gmail.com');
  await page.fill('input[name="password"]', 'Admin@123');
  await page.click('button[type="submit"]');
  await page.waitForURL(/dashboard\/admin-home/, { timeout: 10000 });
}

// Helper: open the Place Order form and fill it
async function openAndFillOrderForm(page: any) {
  await page.goto('/dashboard/orders');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Click Place New Order
  const placeNewBtn = page.locator('.header-right button.btn-primary');
  await placeNewBtn.waitFor({ state: 'visible', timeout: 8000 });
  await placeNewBtn.click();
  await page.waitForSelector('.form-card', { timeout: 8000 });

  // Wait for products loading to disappear (may take longer for API call)
  try {
    await page.waitForSelector('.form-card .loading', { state: 'visible', timeout: 3000 });
  } catch {
    // Loading may already be done
  }
  await page.waitForSelector('.form-card .loading', { state: 'hidden', timeout: 20000 });

  // Wait for products section or warn box to appear
  await page.waitForSelector('.items-section, .warn-box', { timeout: 15000 });

  // Check if products are available
  const warnBox = page.locator('.warn-box');
  const hasWarnBox = await warnBox.count() > 0;
  if (hasWarnBox) {
    const warnText = await warnBox.textContent();
    if (warnText?.includes('No products')) {
      throw new Error('No products in stock — cannot fill order form');
    }
  }

  // Select delivery city
  const citySelect = page.locator('select[name="customer_address"]');
  await citySelect.waitFor({ state: 'visible', timeout: 10000 });
  await citySelect.selectOption({ index: 1 }); // Select first available city

  // Select first available product
  const productSelect = page.locator('.item-row select').first();
  await productSelect.waitFor({ state: 'visible', timeout: 10000 });
  await productSelect.selectOption({ index: 1 }); // First real product

  // Set quantity to 1
  const qtyInput = page.locator('.item-row input[type="number"]').first();
  await qtyInput.fill('1');
}

// ─── PW-11: Create valid order ────────────────────────────────────────────────
test('PW-11: Customer can place a valid order and it appears as pending', async ({ page }) => {
  await loginAsCustomer(page);
  await openAndFillOrderForm(page);

  // Click Place Order
  const placeBtn = page.locator('.form-card button.btn-primary');
  await placeBtn.click();

  // Wait for success message
  const successBox = page.locator('.success-box');
  await expect(successBox).toBeVisible({ timeout: 10000 });

  // The orders list should now show a pending order
  const tableText = await page.locator('.list-card').textContent();
  expect(tableText).toMatch(/pending/i);
});

// ─── PW-12: Reject order with insufficient stock ─────────────────────────────
test('PW-12: Order with excessive quantity is rejected with error', async ({ page }) => {
  await loginAsCustomer(page);

  await page.goto('/dashboard/orders');
  await page.waitForSelector('h1', { timeout: 8000 });

  await page.click('button.btn-primary');
  await page.waitForSelector('.form-card', { timeout: 8000 });

  // Wait for city select to appear (indicates products loaded)
  await page.waitForSelector('.form-card .loading', { state: 'hidden', timeout: 15000 });

  // Select delivery city
  const citySelect = page.locator('select[name="customer_address"]');
  await citySelect.waitFor({ state: 'visible', timeout: 10000 });
  await citySelect.selectOption({ index: 1 });

  // Wait for the item-row to appear
  await page.waitForSelector('.item-row', { timeout: 10000 });

  // Select first available product
  const productSelect = page.locator('.item-row select').first();
  await productSelect.waitFor({ state: 'visible', timeout: 10000 });
  await productSelect.selectOption({ index: 1 });

  // Enter a quantity far exceeding stock (99999)
  const qtyInput = page.locator('.item-row input[type="number"]').first();
  await qtyInput.fill('99999');

  // Try to place order
  const placeBtn = page.locator('.form-card button.btn-primary');
  await placeBtn.click();

  // Expect an error message (either UI validation or API error)
  const errorBox = page.locator('.form-card .error-box, .form-card [class*="error"]');
  await expect(errorBox).toBeVisible({ timeout: 8000 });
});

// ─── PW-13: Double-click does not create duplicate orders (idempotency) ───────
test('PW-13: Double-clicking Place Order does not create duplicate orders', async ({ page }) => {
  await loginAsCustomer(page);
  await openAndFillOrderForm(page);

  // Count current orders before placing
  const ordersBefore = await page.locator('.list-card table tbody tr').count();

  // Double-click Place Order button rapidly
  const placeBtn = page.locator('.form-card button.btn-primary');
  await placeBtn.click();
  // Attempt to click again immediately (idempotency key prevents duplicate)
  try {
    await placeBtn.click({ timeout: 500 });
  } catch {
    // Button may be disabled or form closed — that's acceptable
  }

  // Wait for success
  const successBox = page.locator('.success-box');
  await expect(successBox).toBeVisible({ timeout: 10000 });

  // Verify only one new order was added
  // Reload orders list
  await page.click('button.btn-refresh');
  await page.waitForTimeout(1500);

  const ordersAfter = await page.locator('.list-card table tbody tr').count();
  // Should have added at most 1 new order
  expect(ordersAfter - ordersBefore).toBeLessThanOrEqual(1);
});

// ─── PW-14: Order status can be advanced by Admin ────────────────────────────
test('PW-14: Admin can advance a confirmed order status to processing', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/orders');
  await page.waitForSelector('.list-card', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Look for a confirmed order
  const confirmedRow = page.locator('.list-card table tbody tr', { hasText: 'confirmed' }).first();
  const hasConfirmed = await confirmedRow.count();

  if (hasConfirmed === 0) {
    test.skip(true, 'No confirmed orders available to advance status');
    return;
  }

  // Click View on the confirmed order
  await confirmedRow.locator('button.btn-view').click();
  await page.waitForSelector('.detail-panel', { timeout: 8000 });

  // Click Start Processing button
  const processingBtn = page.locator('button.btn-status.processing');
  await expect(processingBtn).toBeVisible({ timeout: 5000 });
  await processingBtn.click();

  // Wait for success message
  const successBox = page.locator('.detail-panel .success-box');
  await expect(successBox).toBeVisible({ timeout: 8000 });

  // Status badge should now show processing
  const statusBadge = page.locator('.detail-header .status-badge');
  await expect(statusBadge).toContainText(/processing/i, { timeout: 5000 });
});

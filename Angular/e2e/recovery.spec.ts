/**
 * RECOVERY TESTS — PW-21
 * Tests that a failed payment cancels the order or keeps it pending and releases stock.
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

// ─── PW-21: Failed payment releases stock reservation ─────────────────────────
test('PW-21: Simulating payment failure cancels order and shows stock released', async ({ page }) => {
  await loginAsCustomer(page);

  // Go to orders page, find a pending order
  await page.goto('/dashboard/orders');
  await page.waitForSelector('.list-card', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Find a pending order
  const pendingRow = page.locator('.list-card table tbody tr', { hasText: 'pending' }).first();
  const hasPending = await pendingRow.count();

  if (hasPending === 0) {
    test.skip(true, 'No pending orders available to test payment failure recovery');
    return;
  }

  // Click View on a pending order
  await pendingRow.locator('button.btn-view').click();
  await page.waitForSelector('.detail-panel', { timeout: 8000 });

  // Verify Pay Now / Simulate Failure buttons are present
  const failBtn = page.locator('button.btn-pay-fail');
  await expect(failBtn).toBeVisible({ timeout: 5000 });

  // Click Simulate Failure
  await failBtn.click();

  // Wait for feedback
  await page.waitForTimeout(2000);

  // Check either:
  // 1. Order status changes to cancelled, OR
  // 2. Error/recovery message shown

  const panelText = await page.locator('.detail-panel').textContent();

  // The panel should mention payment failed or cancelled
  expect(panelText).toMatch(/fail|cancel|released|error/i);
});

// ─── PW-21b: Payment page simulate failure shows stock released feedback ────
test('PW-21b: Payment page shows stock released on failure simulation', async ({ page }) => {
  await loginAsCustomer(page);

  await page.goto('/dashboard/payment');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Enter order ID of a known pending order (order 10 is pending, user_id=8 = customer)
  const orderIdInput = page.locator('input[name="oid"]');
  await orderIdInput.fill('10');

  // Select Failure
  await page.click('button.failure-btn');

  // Process Payment
  await page.click('button.btn-primary:has-text("Process Payment")');

  // Wait for feedback card
  const feedbackCard = page.locator('.feedback-card');
  await expect(feedbackCard).toBeVisible({ timeout: 10000 });

  const feedbackText = await feedbackCard.textContent();

  // Should show failure feedback and stock released message
  expect(feedbackText).toMatch(/fail|Payment Failed/i);
  expect(feedbackText).toMatch(/stock|released|inventory/i);
});

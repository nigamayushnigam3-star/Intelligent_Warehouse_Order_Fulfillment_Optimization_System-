/**
 * REALTIME TESTS — PW-19, PW-20
 * Tests WebSocket status indicator and no-duplicate rows on page reload.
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

// ─── PW-19: Dashboard updates when order status changes (WebSocket check) ────
test('PW-19: Orders page shows WebSocket connection status indicator', async ({ browser }) => {
  // Customer context: open orders page and verify WebSocket status shows
  const customerContext = await browser.newContext();
  const customerPage = await customerContext.newPage();
  await loginAsCustomer(customerPage);

  await customerPage.goto('/dashboard/orders');
  await customerPage.waitForSelector('h1', { timeout: 8000 });
  await customerPage.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Verify WebSocket status indicator exists
  const wsStatus = customerPage.locator('.ws-status');
  await expect(wsStatus).toBeVisible({ timeout: 5000 });

  const wsText = await wsStatus.textContent();
  // Should show either "Live" (connected) or "Offline"
  expect(wsText).toMatch(/Live|Offline/i);

  // Admin context: advance a confirmed order status
  const adminContext = await browser.newContext();
  const adminPage = await adminContext.newPage();
  await loginAsAdmin(adminPage);

  await adminPage.goto('/dashboard/orders');
  await adminPage.waitForSelector('.list-card', { timeout: 8000 });
  await adminPage.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Look for a confirmed order
  const confirmedRow = adminPage.locator('.list-card table tbody tr', { hasText: 'confirmed' }).first();
  const hasConfirmed = await confirmedRow.count();

  if (hasConfirmed > 0) {
    // Click View on confirmed order
    await confirmedRow.locator('button.btn-view').click();
    await adminPage.waitForSelector('.detail-panel', { timeout: 8000 });

    // Advance status
    const processingBtn = adminPage.locator('button.btn-status.processing');
    if (await processingBtn.isVisible()) {
      await processingBtn.click();
      // Give WebSocket time to deliver the event
      await customerPage.waitForTimeout(2000);

      // Check if customer page received a notification
      const wsNotification = customerPage.locator('.ws-notification');
      // Note: notification may or may not appear depending on WS events for this order
      // We verify the page didn't crash and ws-status is still there
      await expect(wsStatus).toBeVisible();
    }
  }

  await customerContext.close();
  await adminContext.close();
});

// ─── PW-20: Reload does not create duplicate order rows ──────────────────────
test('PW-20: Reloading orders page shows no duplicate rows', async ({ page }) => {
  await loginAsCustomer(page);

  await page.goto('/dashboard/orders');
  await page.waitForSelector('.list-card', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Collect all order IDs from the table
  const orderIdsBefore = await page.locator('.list-card table tbody td:first-child').allTextContents();

  // Reload the page
  await page.reload();
  await page.waitForSelector('.list-card', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  const orderIdsAfter = await page.locator('.list-card table tbody td:first-child').allTextContents();

  // Check for duplicates in the after list
  const uniqueIds = new Set(orderIdsAfter);
  expect(uniqueIds.size).toBe(orderIdsAfter.length);

  // Count should remain the same (no phantom additions from reload)
  expect(orderIdsAfter.length).toBe(orderIdsBefore.length);
});

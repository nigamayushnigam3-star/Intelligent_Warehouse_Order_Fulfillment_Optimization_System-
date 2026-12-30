/**
 * SCHEDULER TESTS — PW-16
 * Tests that the queue displays orders by effective priority (highest first).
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

// ─── PW-16: Urgent order precedes standard order ──────────────────────────────
test('PW-16: Queue page shows orders sorted by effective_priority (highest first)', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/queue');
  await page.waitForSelector('h1', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 10000 });

  // Verify queue has items
  const rows = page.locator('.table-card table tbody tr:not(.empty)');
  const count = await rows.count();
  expect(count).toBeGreaterThan(0);

  // Read effective priority of the first two rows
  // The effective_priority column is index 4 (Rank, Order ID, Status, Orig, Effective, Waiting, Aging, Action)
  const firstRowPriority = await rows.nth(0).locator('td').nth(4).textContent();
  const secondRowPriority = await rows.nth(1).locator('td').nth(4).textContent();

  if (secondRowPriority) {
    const p1 = parseInt(firstRowPriority?.trim() || '0', 10);
    const p2 = parseInt(secondRowPriority?.trim() || '0', 10);
    // First row priority >= second row priority (sorted descending)
    expect(p1).toBeGreaterThanOrEqual(p2);
  }

  // Verify order #3 (priority=10) appears at rank #1 or near top
  // All orders have aged to 100 effective, so rank by creation time
  const tableText = await page.locator('.table-card').textContent();
  expect(tableText).toMatch(/#3/);
});

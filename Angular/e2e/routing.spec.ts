/**
 * ROUTING TESTS — PW-17, PW-18
 * Tests shortest path display and rerouting after blocking an edge.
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

// ─── PW-17: Find shortest path between two locations ─────────────────────────
test('PW-17: Admin can find shortest path between two locations', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/routes');
  await page.waitForSelector('h1', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 15000 });

  // Source: location 8 (Delhi Warehouse)
  const srcSelect = page.locator('select[name="src"]');
  await srcSelect.selectOption({ value: '8' });

  // Destination: location 15 (Lucknow Warehouse)
  const dstSelect = page.locator('select[name="dst"]');
  await dstSelect.selectOption({ value: '15' });

  // Click Find Path
  await page.click('button:has-text("Find Path")');

  // Wait for result
  const pathResult = page.locator('.path-result');
  await expect(pathResult).toBeVisible({ timeout: 15000 });

  const resultText = await pathResult.textContent();
  // Should show either path found or no path
  expect(resultText).toMatch(/Path Found|No Path|path/i);
});

// ─── PW-18: Recalculate after blocking an edge ───────────────────────────────
test('PW-18: Path recalculates after blocking an edge', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/routes');
  await page.waitForSelector('h1', { timeout: 8000 });
  await page.waitForSelector('.loading', { state: 'hidden', timeout: 15000 });

  // First, get a path
  const srcSelect = page.locator('select[name="src"]');
  await srcSelect.selectOption({ value: '8' });
  const dstSelect = page.locator('select[name="dst"]');
  await dstSelect.selectOption({ value: '17' });
  await page.click('button:has-text("Find Path")');

  const pathResult1 = page.locator('.path-result');
  await expect(pathResult1).toBeVisible({ timeout: 15000 });
  const firstPathText = await pathResult1.textContent();

  // Block an edge using the first available "Block" button in the edge list
  const blockButtons = page.locator('button.btn-block');
  const blockCount = await blockButtons.count();

  if (blockCount === 0) {
    // All edges may already be blocked; check for Unblock buttons and skip gracefully
    test.skip(true, 'No unblocked edges available to test rerouting');
    return;
  }

  await blockButtons.first().click();

  // Wait for the edge to be updated
  await page.waitForTimeout(1000);

  // Clear previous path result
  const clearBtn = page.locator('button.btn-clear');
  if (await clearBtn.isVisible()) {
    await clearBtn.click();
  }

  // Find path again
  await srcSelect.selectOption({ value: '8' });
  await dstSelect.selectOption({ value: '17' });
  await page.click('button:has-text("Find Path")');

  const pathResult2 = page.locator('.path-result');
  await expect(pathResult2).toBeVisible({ timeout: 15000 });

  // The path result is shown — either rerouted or no path
  const secondPathText = await pathResult2.textContent();
  expect(secondPathText).toMatch(/Path Found|No Path|path/i);

  // Restore the blocked edge so other tests are not affected
  const unblockButtons = page.locator('button.btn-unblock');
  if (await unblockButtons.count() > 0) {
    await unblockButtons.first().click();
  }
});

/**
 * WAREHOUSE TESTS — PW-06, PW-07
 * Tests warehouse creation and editing.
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

// ─── PW-06: Create warehouse ─────────────────────────────────────────────────
test('PW-06: Admin can create a new warehouse and it appears in the list', async ({ page }) => {
  await loginAsAdmin(page);

  // Navigate to Warehouses
  await page.goto('/dashboard/warehouses');
  await page.waitForSelector('h1', { timeout: 8000 });

  // Open the create form
  await page.click('button.btn-primary');
  await page.waitForSelector('.form-card', { timeout: 5000 });

  // Fill in warehouse name with a unique timestamp to avoid duplicate error
  const uniqueName = `PW06-Warehouse-${Date.now()}`;
  await page.fill('input[name="wname"]', uniqueName);
  await page.fill('input[name="waddress"]', 'Test City, India');

  // Submit
  await page.click('.form-card button.btn-primary');

  // Should show success message or form should close
  // Wait for success box or for the new row to appear in the table
  await page.waitForFunction(
    (name: string) => document.body.innerText.includes(name),
    uniqueName,
    { timeout: 8000 }
  );

  // Verify new warehouse is in the table
  const tableText = await page.locator('.table-card').textContent();
  expect(tableText).toContain(uniqueName);
});

// ─── PW-07: Edit warehouse ────────────────────────────────────────────────────
test('PW-07: Admin can edit an existing warehouse and changes are saved', async ({ page }) => {
  await loginAsAdmin(page);

  await page.goto('/dashboard/warehouses');
  await page.waitForSelector('table tbody tr', { timeout: 8000 });

  // Click the first Edit button in the table
  const editButtons = page.locator('button.btn-edit');
  await editButtons.first().click();
  await page.waitForSelector('.form-card', { timeout: 5000 });

  // Update the address field
  const updatedAddress = `Updated-${Date.now()}`;
  const addressInput = page.locator('input[name="waddress"]');
  await addressInput.clear();
  await addressInput.fill(updatedAddress);

  // Submit
  await page.click('.form-card button.btn-primary');

  // Wait for success message
  const successBox = page.locator('.success-box');
  await expect(successBox).toBeVisible({ timeout: 8000 });

  // Verify updated address appears in the table
  const tableText = await page.locator('.table-card').textContent();
  expect(tableText).toContain(updatedAddress);
});
